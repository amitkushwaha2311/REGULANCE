"""FastAPI /api/v1/* routes strictly matching API_CONTRACT.md (zero hidden rule logic)."""

import json
from datetime import UTC, date, datetime
from typing import Any

from fastapi import APIRouter, Depends, File, Form, HTTPException, Response, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.core.uploads import UploadTooLargeError, read_upload_bounded, sanitize_filename

from backend.app.db.models import (
    BusinessFact,
    BusinessProfile,
    Clarification,
    Decision,
    DecisionPack,
    DocumentRecord,
    Escalation,
    Evidence,
    LanguageInteraction,
    RegulatorySource,
    Rule,
    RuleVersion,
    UserConfirmation,
)
from backend.app.db.session import get_db
from backend.app.language.providers import INDIC_ASR_LANGUAGES, INDIC_TTS_LANGUAGES, check_provider_readiness
from backend.app.language.service import (
    LOW_CONFIDENCE_THRESHOLD,
    SUPPORTED_LANGUAGES,
    extract_merged_candidates,
    synthesize_speech_or_fallback,
    transcribe_audio_or_fallback,
    translate_text_or_fallback,
    validate_audio_bytes,
)
from backend.app.schemas.api import (
    BusinessCreateRequest,
    BusinessPatchRequest,
    DecisionPackCreateRequest,
    DocumentVerifyRequest,
    EscalationCreateRequest,
    EscalationUpdateRequest,
    EvaluationRequest,
    FactConfirmRequest,
    FactCorrectRequest,
    FactsCreateRequest,
    SynthesizeRequest,
    TranscriptIntakeRequest,
    TranslateRequest,
)
from backend.app.services.audit import log_audit_event
from backend.app.services.decision_pack_service import (
    generate_and_persist_decision_pack,
    get_verified_decision_pack,
    render_decision_pack_pdf,
)
from backend.app.services.document_service import (
    compute_document_checklist,
    derive_document_status,
    record_document_submission,
    review_document_record,
)
from backend.app.services.evaluation_service import run_evaluation
from backend.app.services.mock_escalation_service import (
    build_mock_submission_package,
    build_structured_mock_application,
    compute_readiness_state,
    create_escalation,
    update_escalation_workflow,
)

router = APIRouter(prefix="/api/v1")


def _get_profile_or_404(db: Session, business_id: str) -> BusinessProfile:
    prof = db.get(BusinessProfile, business_id)
    if not prof:
        raise HTTPException(status_code=404, detail={"error_code": "NOT_FOUND", "message": "Business not found"})
    return prof


@router.post("/businesses", status_code=201)
def create_business(req: BusinessCreateRequest, db: Session = Depends(get_db)) -> dict[str, Any]:
    prof = BusinessProfile(
        business_name=req.business_name,
        primary_activity=req.primary_activity,
        operating_states=req.operating_states,
        preferred_lang=req.preferred_lang,
        entity_type=req.entity_type,
    )
    db.add(prof)
    db.flush()
    log_audit_event(db, profile_id=prof.profile_id, event_type="BUSINESS_CREATED", actor="user", payload={"business_name": req.business_name})
    db.commit()
    return {"business_id": prof.profile_id, "created_at": prof.created_at.isoformat()}


@router.get("/businesses/{business_id}")
def get_business(business_id: str, db: Session = Depends(get_db)) -> dict[str, Any]:
    prof = _get_profile_or_404(db, business_id)
    facts = db.scalars(select(BusinessFact).where(BusinessFact.profile_id == business_id, BusinessFact.is_active.is_(True))).all()
    return {
        "profile": {
            "business_id": prof.profile_id,
            "business_name": prof.business_name,
            "entity_type": prof.entity_type,
            "operating_states": prof.operating_states,
            "primary_activity": prof.primary_activity,
            "preferred_lang": prof.preferred_lang,
        },
        "confirmed_facts": [
            {"fact_id": f.fact_id, "fact_key": f.fact_key, "value": f.value_json, "unit": f.unit}
            for f in facts if f.user_confirmed
        ],
        "unconfirmed_facts": [
            {"fact_id": f.fact_id, "fact_key": f.fact_key, "value": f.value_json, "unit": f.unit}
            for f in facts if not f.user_confirmed
        ],
    }


@router.patch("/businesses/{business_id}")
def patch_business(business_id: str, req: BusinessPatchRequest, db: Session = Depends(get_db)) -> dict[str, Any]:
    prof = _get_profile_or_404(db, business_id)
    if req.business_name is not None:
        prof.business_name = req.business_name
    if req.entity_type is not None:
        prof.entity_type = req.entity_type
    if req.operating_states is not None:
        prof.operating_states = req.operating_states
    log_audit_event(db, profile_id=prof.profile_id, event_type="BUSINESS_UPDATED", actor="user", payload=req.model_dump(exclude_none=True))
    db.commit()
    return {"business_id": prof.profile_id, "business_name": prof.business_name, "entity_type": prof.entity_type, "operating_states": prof.operating_states}


@router.post("/businesses/{business_id}/facts", status_code=201)
def create_facts(business_id: str, req: FactsCreateRequest, db: Session = Depends(get_db)) -> dict[str, Any]:
    _get_profile_or_404(db, business_id)
    if req.interaction_id:
        inter = db.get(LanguageInteraction, req.interaction_id)
        if not inter or inter.profile_id != business_id:
            raise HTTPException(status_code=404, detail={"error_code": "NOT_FOUND", "message": "Language interaction not found for business."})
    created = []
    for item in req.facts:
        older_drafts = db.scalars(
            select(BusinessFact).where(
                BusinessFact.profile_id == business_id,
                BusinessFact.fact_key == item.fact_key,
                BusinessFact.is_active.is_(True),
                BusinessFact.user_confirmed.is_(False),
            )
        ).all()
        for draft in older_drafts:
            draft.is_active = False
        f = BusinessFact(
            profile_id=business_id,
            interaction_id=req.interaction_id,
            fact_key=item.fact_key,
            value_json=item.value,
            unit=item.unit,
            confidence=item.confidence,
            user_confirmed=False,
        )
        db.add(f)
        db.flush()
        created.append({"fact_id": f.fact_id, "fact_key": f.fact_key, "value": f.value_json, "unit": f.unit, "user_confirmed": False})
    log_audit_event(
        db,
        profile_id=business_id,
        event_type="FACTS_CREATED",
        actor="user",
        payload={
            "fact_count": len(created),
            "fact_keys": [c["fact_key"] for c in created],
            "interaction_id": req.interaction_id,
        },
    )
    db.commit()
    return {"facts": created}


@router.post("/facts/{fact_id}/confirm")
def confirm_fact(fact_id: str, _req: FactConfirmRequest, db: Session = Depends(get_db)) -> dict[str, Any]:
    fact = db.get(BusinessFact, fact_id)
    if not fact:
        raise HTTPException(status_code=404, detail={"error_code": "NOT_FOUND", "message": "Fact not found"})
    if not fact.is_active and not fact.user_confirmed:
        raise HTTPException(status_code=409, detail={"error_code": "CONFLICT", "message": "Fact draft has been superseded."})
    if not fact.user_confirmed:
        # Deactivate older confirmed facts with same key
        older = db.scalars(
            select(BusinessFact).where(
                BusinessFact.profile_id == fact.profile_id,
                BusinessFact.fact_key == fact.fact_key,
                BusinessFact.fact_id != fact.fact_id,
                BusinessFact.is_active.is_(True),
            )
        ).all()
        for o in older:
            o.is_active = False
        fact.user_confirmed = True
        db.add(UserConfirmation(fact_id=fact.fact_id, profile_id=fact.profile_id, action="CONFIRM", confirmed_value=fact.value_json))
        log_audit_event(db, profile_id=fact.profile_id, event_type="FACT_CONFIRMED", actor="user", payload={"fact_id": fact_id, "fact_key": fact.fact_key})
        db.commit()
    return {"fact_id": fact.fact_id, "user_confirmed": True, "confirmed_at": datetime.now(UTC).isoformat()}


@router.post("/facts/{fact_id}/correct")
def correct_fact(fact_id: str, req: FactCorrectRequest, db: Session = Depends(get_db)) -> dict[str, Any]:
    fact = db.get(BusinessFact, fact_id)
    if not fact:
        raise HTTPException(status_code=404, detail={"error_code": "NOT_FOUND", "message": "Fact not found"})
    if not fact.is_active and not fact.user_confirmed:
        raise HTTPException(status_code=409, detail={"error_code": "CONFLICT", "message": "Fact draft has been superseded."})
    older = db.scalars(
        select(BusinessFact).where(
            BusinessFact.profile_id == fact.profile_id,
            BusinessFact.fact_key == fact.fact_key,
            BusinessFact.fact_id != fact.fact_id,
            BusinessFact.is_active.is_(True),
        )
    ).all()
    for o in older:
        o.is_active = False
    prev = fact.value_json
    fact.value_json = req.corrected_value
    if req.unit is not None:
        fact.unit = req.unit
    fact.is_active = True
    fact.user_confirmed = True
    db.add(UserConfirmation(fact_id=fact.fact_id, profile_id=fact.profile_id, action="CORRECT", previous_value=prev, confirmed_value=req.corrected_value))
    log_audit_event(db, profile_id=fact.profile_id, event_type="FACT_CORRECTED", actor="user", payload={"fact_id": fact_id, "fact_key": fact.fact_key, "has_reason": bool(req.reason)})
    db.commit()
    return {"fact_id": fact.fact_id, "value": fact.value_json, "user_confirmed": True}


@router.post("/language/transcribe")
async def language_transcribe(
    lang: str = Form(...),
    business_id: str = Form(...),
    audio: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    _get_profile_or_404(db, business_id)
    if lang not in SUPPORTED_LANGUAGES:
        raise HTTPException(status_code=422, detail={"error_code": "VALIDATION_ERROR", "message": "Invalid language code.", "details": {"field": "lang", "allowed": sorted(SUPPORTED_LANGUAGES)}})
    try:
        data = await read_upload_bounded(audio, max_bytes=settings.max_audio_upload_bytes)
    except UploadTooLargeError:
        raise HTTPException(status_code=413, detail={"error_code": "PAYLOAD_TOO_LARGE", "message": "Audio exceeds 10 MB limit"})
    try:
        validate_audio_bytes(data, audio.content_type)
        res = transcribe_audio_or_fallback(data, lang)
    except ValueError as exc:
        err_code = str(exc)
        if err_code == "AUDIO_TOO_LARGE":
            raise HTTPException(status_code=413, detail={"error_code": "PAYLOAD_TOO_LARGE", "message": "Audio exceeds 10 MB limit"})
        if err_code in {"EMPTY_FILE", "UNSUPPORTED_MEDIA_TYPE", "MAGIC_BYTE_MISMATCH"}:
            raise HTTPException(status_code=422, detail={"error_code": err_code, "message": f"Invalid audio upload: {err_code}"})
        raise HTTPException(status_code=422, detail={"error_code": "VALIDATION_ERROR", "message": err_code})
    translated_en = res["raw_transcript"]
    if translated_en and lang != "en":
        translated_en = translate_text_or_fallback(translated_en, lang, "en")["translated_text"]
    inter = LanguageInteraction(
        profile_id=business_id,
        original_lang=lang,
        raw_transcript=res["raw_transcript"],
        translated_en=translated_en,
        asr_confidence=res["confidence"],
        fallback_used=res["fallback_used"],
    )
    db.add(inter)
    db.flush()
    log_audit_event(
        db,
        profile_id=business_id,
        event_type="AUDIO_TRANSCRIPTION_ATTEMPTED",
        actor="user",
        payload={
            "interaction_id": inter.interaction_id,
            "original_lang": lang,
            "fallback_used": res["fallback_used"],
            "provider": res.get("provider"),
        },
    )
    db.commit()
    return {"interaction_id": inter.interaction_id, **res}


@router.post("/language/intake", status_code=201)
def language_intake(req: TranscriptIntakeRequest, db: Session = Depends(get_db)) -> dict[str, Any]:
    _get_profile_or_404(db, req.business_id)
    cleaned_transcript = req.transcript.strip()
    if not cleaned_transcript:
        raise HTTPException(status_code=422, detail={"error_code": "VALIDATION_ERROR", "message": "Transcript must not be blank."})

    trans_res = translate_text_or_fallback(cleaned_transcript, req.lang, "en")
    translated_en = trans_res["translated_text"]
    effective_asr_confidence = 1.0 if req.asr_confidence is None else req.asr_confidence

    inter: LanguageInteraction | None = None
    if req.interaction_id:
        existing = db.get(LanguageInteraction, req.interaction_id)
        if not existing or existing.profile_id != req.business_id:
            raise HTTPException(status_code=404, detail={"error_code": "NOT_FOUND", "message": "Language interaction not found for business."})
        existing.original_lang = req.lang
        existing.raw_transcript = cleaned_transcript
        existing.translated_en = translated_en
        existing.asr_confidence = effective_asr_confidence
        existing.fallback_used = bool(trans_res.get("fallback_used", False))
        inter = existing
    else:
        inter = LanguageInteraction(
            profile_id=req.business_id,
            original_lang=req.lang,
            raw_transcript=cleaned_transcript,
            translated_en=translated_en,
            asr_confidence=effective_asr_confidence,
            fallback_used=bool(trans_res.get("fallback_used", False)),
        )
        db.add(inter)
        db.flush()

    extracted = extract_merged_candidates(cleaned_transcript, translated_en)
    drafts: list[dict[str, Any]] = []
    for item in extracted:
        older_drafts = db.scalars(
            select(BusinessFact).where(
                BusinessFact.profile_id == req.business_id,
                BusinessFact.fact_key == item["fact_key"],
                BusinessFact.is_active.is_(True),
                BusinessFact.user_confirmed.is_(False),
            )
        ).all()
        for draft in older_drafts:
            draft.is_active = False
        fact = BusinessFact(
            profile_id=req.business_id,
            interaction_id=inter.interaction_id,
            fact_key=item["fact_key"],
            value_json=item["value"],
            unit=item.get("unit"),
            confidence=item["confidence"],
            user_confirmed=False,
        )
        db.add(fact)
        db.flush()
        drafts.append(
            {
                "fact_id": fact.fact_id,
                "interaction_id": inter.interaction_id,
                "fact_key": fact.fact_key,
                "value": fact.value_json,
                "unit": fact.unit,
                "confidence": fact.confidence,
                "user_confirmed": False,
            }
        )

    low_confidence = effective_asr_confidence < LOW_CONFIDENCE_THRESHOLD or any(
        d["confidence"] < LOW_CONFIDENCE_THRESHOLD for d in drafts
    )
    log_audit_event(
        db,
        profile_id=req.business_id,
        event_type="TRANSCRIPT_INTAKE_PROCESSED",
        actor="user",
        payload={
            "interaction_id": inter.interaction_id,
            "original_lang": req.lang,
            "candidate_count": len(drafts),
            "low_confidence": low_confidence,
            "translation_fallback_used": bool(trans_res.get("fallback_used", False)),
        },
    )
    db.commit()
    return {
        "interaction_id": inter.interaction_id,
        "business_id": req.business_id,
        "original_lang": inter.original_lang,
        "raw_transcript": inter.raw_transcript,
        "translated_en": inter.translated_en,
        "translation_fallback_used": bool(trans_res.get("fallback_used", False)),
        "translation_provider": trans_res.get("provider"),
        "asr_confidence": effective_asr_confidence,
        "low_confidence": low_confidence,
        "requires_confirmation": True,
        "candidate_facts": drafts,
    }


@router.post("/language/translate")
def language_translate(req: TranslateRequest) -> dict[str, Any]:
    return translate_text_or_fallback(req.text, req.source_lang, req.target_lang)


@router.post("/language/synthesize")
def language_synthesize(req: SynthesizeRequest) -> dict[str, Any]:
    return synthesize_speech_or_fallback(req.text, req.lang)


@router.get("/language/readiness")
def language_readiness(probe: bool = False) -> dict[str, Any]:
    """Safe provider readiness diagnostics without exposing tokens or sensitive config."""
    timeout = min(settings.ai4bharat_timeout_seconds, 2.0)
    asr = check_provider_readiness(
        endpoint_url=settings.ai4bharat_asr_url,
        supported_languages=INDIC_ASR_LANGUAGES,
        api_token=settings.ai4bharat_api_token,
        timeout_seconds=timeout,
        probe=probe,
    )
    nmt = check_provider_readiness(
        endpoint_url=settings.ai4bharat_nmt_url,
        supported_languages=SUPPORTED_LANGUAGES,
        api_token=settings.ai4bharat_api_token,
        timeout_seconds=timeout,
        probe=probe,
    )
    tts = check_provider_readiness(
        endpoint_url=settings.ai4bharat_tts_url,
        supported_languages=INDIC_TTS_LANGUAGES,
        api_token=settings.ai4bharat_api_token,
        timeout_seconds=timeout,
        probe=probe,
    )
    any_configured = any(p["configured"] for p in (asr, nmt, tts))
    return {
        "mode": "configured" if any_configured else "text_only_fallback",
        "token_configured": bool(settings.ai4bharat_api_token.strip()),
        "timeout_seconds": settings.ai4bharat_timeout_seconds,
        "max_response_bytes": settings.ai4bharat_max_response_bytes,
        "providers": {"asr": asr, "nmt": nmt, "tts": tts},
    }


@router.post("/evaluations")
def create_evaluation(req: EvaluationRequest, db: Session = Depends(get_db)) -> dict[str, Any]:
    prof = _get_profile_or_404(db, req.business_id)
    dec = run_evaluation(db, profile=prof, eval_date=req.eval_date)
    evs = db.scalars(select(Evidence).where(Evidence.decision_id == dec.decision_id)).all()
    clars = db.scalars(select(Clarification).where(Clarification.decision_id == dec.decision_id)).all()
    esc = db.scalar(select(Escalation).where(Escalation.decision_id == dec.decision_id))
    return {
        "evaluation_id": dec.decision_id,
        "rule_version_id": dec.rule_version_id,
        "pathway_tier": dec.pathway_tier,
        "status": dec.status,
        "evidence": [
            {
                "evidence_id": e.evidence_id,
                "source_id": e.source_id,
                "source_version_id": e.source_version_id,
                "effective_date": e.effective_date.isoformat(),
                "provision_ref": e.provision_id,
                "is_conflict_flag": e.is_conflict_flag,
            }
            for e in evs
        ],
        "clarifications": [{"clarification_id": c.clarification_id, "missing_fact_key": c.missing_fact_key, "question_by_lang": c.question_by_lang} for c in clars],
        "escalation": {"escalation_id": esc.escalation_id, "trigger_type": esc.trigger_type, "summary": esc.summary} if esc else None,
    }


@router.get("/evaluations/{evaluation_id}")
def get_evaluation(evaluation_id: str, db: Session = Depends(get_db)) -> dict[str, Any]:
    dec = db.get(Decision, evaluation_id)
    if not dec:
        raise HTTPException(status_code=404, detail={"error_code": "NOT_FOUND", "message": "Evaluation not found"})
    evs = db.scalars(select(Evidence).where(Evidence.decision_id == dec.decision_id)).all()
    return {
        "evaluation_id": dec.decision_id,
        "rule_version_id": dec.rule_version_id,
        "rule_engine_version": dec.rule_engine_version,
        "effective_date_context": dec.effective_date_context.isoformat(),
        "fact_snapshot": dec.fact_snapshot_json,
        "normalized_facts_hash": dec.normalized_facts_hash,
        "decision": {"pathway_tier": dec.pathway_tier, "status": dec.status},
        "evidence": [{"evidence_id": e.evidence_id, "source_id": e.source_id, "source_version_id": e.source_version_id, "sha256_hash": e.sha256_hash} for e in evs],
    }


@router.get("/rules")
def list_rules(as_of_date: date | None = None, db: Session = Depends(get_db)) -> dict[str, Any]:
    rv = db.scalar(select(RuleVersion).limit(1))
    stmt = select(Rule)
    if as_of_date is not None:
        stmt = stmt.where(
            Rule.effective_from <= as_of_date,
            (Rule.effective_to.is_(None)) | (Rule.effective_to >= as_of_date),
        )
    rules = db.scalars(stmt.order_by(Rule.priority)).all()
    return {
        "rule_version_id": rv.rule_version_id if rv else None,
        "as_of_date": as_of_date.isoformat() if as_of_date else None,
        "rules": [
            {
                "rule_id": r.rule_id,
                "name": r.name,
                "priority": r.priority,
                "effective_from": r.effective_from.isoformat(),
                "effective_to": r.effective_to.isoformat() if r.effective_to else None,
            }
            for r in rules
        ],
    }


@router.get("/sources")
def list_sources(status: str | None = None, db: Session = Depends(get_db)) -> dict[str, Any]:
    q = select(RegulatorySource)
    if status:
        q = q.where(RegulatorySource.superseded_status == status)
    rows = db.scalars(q).all()
    return {
        "sources": [
            {"source_id": s.source_id, "source_version_id": s.source_version_id, "title": s.title, "effective_date": s.effective_date.isoformat(), "superseded_status": s.superseded_status, "sha256_hash": s.sha256_hash}
            for s in rows
        ]
    }


@router.post("/documents", status_code=201)
async def upload_document(
    business_id: str = Form(...),
    doc_id: str = Form(...),
    declared_ready: bool = Form(False),
    extracted_meta_json: str | None = Form(None),
    file: UploadFile | None = File(None),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    prof = _get_profile_or_404(db, business_id)
    content: bytes | None = None
    if file is not None:
        try:
            content = await read_upload_bounded(file, max_bytes=settings.max_doc_upload_bytes)
        except UploadTooLargeError:
            raise HTTPException(status_code=413, detail={"error_code": "FILE_TOO_LARGE", "message": "Document exceeds 5 MB limit"})
    safe_name = sanitize_filename(file.filename) if file else None
    meta = None
    if extracted_meta_json:
        try:
            parsed = json.loads(extracted_meta_json)
            if not isinstance(parsed, dict):
                raise ValueError("extracted_meta_json must be a JSON object")
            meta = parsed
        except (json.JSONDecodeError, ValueError) as exc:
            raise HTTPException(
                status_code=422,
                detail={"error_code": "VALIDATION_ERROR", "message": "Invalid extracted_meta_json.", "details": {"reason": str(exc)}},
            )
    try:
        rec = record_document_submission(
            db,
            profile=prof,
            doc_id=doc_id,
            declared_ready=declared_ready,
            file_name=safe_name,
            mime_type=file.content_type if file else None,
            content=content,
            extracted_meta=meta,
        )
    except ValueError as exc:
        code = 413 if str(exc) == "FILE_TOO_LARGE" else 422
        raise HTTPException(status_code=code, detail={"error_code": str(exc), "message": str(exc)})
    return {
        "doc_record_id": rec.doc_record_id,
        "doc_id": rec.doc_id,
        "requirement_applicability": rec.requirement_applicability,
        "upload_presence": rec.upload_presence,
        "validity_status": rec.validity_status,
        "checklist_state": rec.checklist_state,
        "document_status": derive_document_status(
            rec.requirement_applicability,
            rec.upload_presence,
            rec.validity_status,
            review_decision=(rec.extracted_meta or {}).get("review_decision"),
        ),
        "warnings": (rec.extracted_meta or {}).get("warnings", []),
    }


@router.post("/documents/{doc_record_id}/verify")
def verify_document_record(doc_record_id: str, req: DocumentVerifyRequest, db: Session = Depends(get_db)) -> dict[str, Any]:
    rec = db.get(DocumentRecord, doc_record_id)
    if not rec:
        raise HTTPException(status_code=404, detail={"error_code": "NOT_FOUND", "message": "Document record not found"})
    if rec.profile_id != req.business_id:
        raise HTTPException(status_code=403, detail={"error_code": "FORBIDDEN", "message": "Access denied for this business_id."})
    try:
        updated = review_document_record(db, doc_record=rec, decision=req.decision, reviewer=req.reviewer, notes=req.notes)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail={"error_code": str(exc), "message": str(exc)})
    return {
        "doc_record_id": updated.doc_record_id,
        "doc_id": updated.doc_id,
        "validity_status": updated.validity_status,
        "checklist_state": updated.checklist_state,
        "document_status": derive_document_status(
            updated.requirement_applicability,
            updated.upload_presence,
            updated.validity_status,
            review_decision=(updated.extracted_meta or {}).get("review_decision"),
        ),
        "review_provenance": (updated.extracted_meta or {}).get("review_provenance"),
    }


@router.get("/businesses/{business_id}/mock-application")
def get_mock_application(business_id: str, db: Session = Depends(get_db)) -> dict[str, Any]:
    prof = _get_profile_or_404(db, business_id)
    app_pkg = build_structured_mock_application(db, profile=prof)
    log_audit_event(
        db,
        profile_id=prof.profile_id,
        event_type="MOCK_APPLICATION_GENERATED",
        actor="user",
        payload={"pathway_tier": app_pkg["pathway_tier"], "form_type": app_pkg["form_type"], "readiness_state": app_pkg["readiness_state"]},
    )
    db.commit()
    return app_pkg


@router.get("/documents/checklist/{business_id}")
def get_checklist(business_id: str, db: Session = Depends(get_db)) -> dict[str, Any]:
    prof = _get_profile_or_404(db, business_id)
    checklist = compute_document_checklist(db, profile=prof)
    latest_dec = db.scalar(select(Decision).where(Decision.profile_id == business_id).order_by(Decision.evaluated_at.desc()).limit(1))
    has_esc = bool(latest_dec and db.scalar(select(Escalation).where(Escalation.decision_id == latest_dec.decision_id)) is not None)
    readiness = compute_readiness_state(latest_dec, checklist, has_esc)
    mock_pkg = build_mock_submission_package(db, profile=prof, checklist=checklist)
    return {"business_id": business_id, "readiness_state": readiness, "checklist": checklist, "mock_submission": mock_pkg}


@router.post("/escalations", status_code=201)
def post_escalation(req: EscalationCreateRequest, db: Session = Depends(get_db)) -> dict[str, Any]:
    prof = _get_profile_or_404(db, req.business_id)
    dec = db.get(Decision, req.evaluation_id)
    if not dec or dec.profile_id != prof.profile_id:
        raise HTTPException(status_code=404, detail={"error_code": "NOT_FOUND", "message": "Evaluation not found for business"})
    esc = create_escalation(
        db,
        profile=prof,
        decision_id=req.evaluation_id,
        trigger_type=req.trigger_type,
        summary=req.notes or "Manual or rule-triggered escalation.",
        conflicting_source_ids=req.conflicting_source_ids,
    )
    return {
        "escalation_id": esc.escalation_id,
        "trigger_type": esc.trigger_type,
        "status": esc.status,
        "summary": esc.summary,
        "recommended_authority": esc.recommended_authority,
    }


@router.get("/businesses/{business_id}/escalations")
def list_business_escalations(business_id: str, db: Session = Depends(get_db)) -> dict[str, Any]:
    _get_profile_or_404(db, business_id)
    rows = db.scalars(
        select(Escalation).where(Escalation.profile_id == business_id).order_by(Escalation.created_at.desc())
    ).all()
    return {
        "business_id": business_id,
        "items": [
            {
                "escalation_id": e.escalation_id,
                "evaluation_id": e.decision_id,
                "trigger_type": e.trigger_type,
                "status": e.status,
                "summary": e.summary,
                "conflicting_source_ids": e.conflicting_source_ids or [],
                "recommended_authority": e.recommended_authority,
                "assigned_reviewer": e.assigned_reviewer,
                "resolution_notes": e.resolution_notes,
                "resolution_evidence": e.resolution_evidence or [],
                "created_at": _iso_utc(e.created_at),
                "updated_at": _iso_utc(e.updated_at),
                "resolved_at": _iso_utc(e.resolved_at) if e.resolved_at else None,
            }
            for e in rows
        ],
    }


@router.get("/escalations/{escalation_id}")
def get_escalation(escalation_id: str, business_id: str | None = None, db: Session = Depends(get_db)) -> dict[str, Any]:
    esc = db.get(Escalation, escalation_id)
    if not esc:
        raise HTTPException(status_code=404, detail={"error_code": "NOT_FOUND", "message": "Escalation not found"})
    if business_id is not None and esc.profile_id != business_id:
        raise HTTPException(status_code=403, detail={"error_code": "FORBIDDEN", "message": "Access denied for this business_id."})
    return {
        "escalation_id": esc.escalation_id,
        "business_id": esc.profile_id,
        "evaluation_id": esc.decision_id,
        "trigger_type": esc.trigger_type,
        "status": esc.status,
        "summary": esc.summary,
        "conflicting_source_ids": esc.conflicting_source_ids,
        "recommended_authority": esc.recommended_authority,
        "assigned_reviewer": esc.assigned_reviewer,
        "resolution_notes": esc.resolution_notes,
        "resolution_evidence": esc.resolution_evidence,
        "created_at": _iso_utc(esc.created_at),
        "updated_at": _iso_utc(esc.updated_at),
        "resolved_at": _iso_utc(esc.resolved_at) if esc.resolved_at else None,
    }


@router.patch("/escalations/{escalation_id}")
def patch_escalation(escalation_id: str, req: EscalationUpdateRequest, db: Session = Depends(get_db)) -> dict[str, Any]:
    esc = db.get(Escalation, escalation_id)
    if not esc:
        raise HTTPException(status_code=404, detail={"error_code": "NOT_FOUND", "message": "Escalation not found"})
    if esc.profile_id != req.business_id:
        raise HTTPException(status_code=403, detail={"error_code": "FORBIDDEN", "message": "Access denied for this business_id."})
    try:
        updated = update_escalation_workflow(
            db,
            escalation=esc,
            new_status=req.status,
            assigned_reviewer=req.assigned_reviewer,
            resolution_notes=req.resolution_notes,
            resolution_evidence=req.resolution_evidence,
        )
    except PermissionError as exc:
        raise HTTPException(status_code=409, detail={"error_code": "NON_BYPASSABLE_CONFLICT", "message": str(exc)})
    except ValueError as exc:
        raise HTTPException(status_code=422, detail={"error_code": str(exc), "message": str(exc)})
    return {
        "escalation_id": updated.escalation_id,
        "business_id": updated.profile_id,
        "status": updated.status,
        "assigned_reviewer": updated.assigned_reviewer,
        "resolution_notes": updated.resolution_notes,
        "resolution_evidence": updated.resolution_evidence,
        "updated_at": _iso_utc(updated.updated_at),
        "resolved_at": _iso_utc(updated.resolved_at) if updated.resolved_at else None,
    }


def _iso_utc(dt: datetime) -> str:
    return (dt.replace(tzinfo=UTC) if dt.tzinfo is None else dt).isoformat()


def _serialize_pack_response(pack: DecisionPack) -> dict[str, Any]:
    return {
        "pack_id": pack.pack_id,
        "business_id": pack.profile_id,
        "evaluation_id": pack.decision_id,
        "pack_sha256": pack.pack_sha256,
        "created_at": _iso_utc(pack.created_at),
        **pack.pack_json,
    }


@router.post("/decision-packs", status_code=201)
def create_decision_pack(req: DecisionPackCreateRequest, db: Session = Depends(get_db)) -> dict[str, Any]:
    prof = _get_profile_or_404(db, req.business_id)
    try:
        pack = generate_and_persist_decision_pack(db, profile=prof, evaluation_id=req.evaluation_id)
    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "NOT_FOUND", "message": f"Cannot build decision pack: {exc}"},
        )
    return _serialize_pack_response(pack)


@router.get("/businesses/{business_id}/decision-packs")
def list_business_decision_packs(business_id: str, db: Session = Depends(get_db)) -> dict[str, Any]:
    _get_profile_or_404(db, business_id)
    packs = db.scalars(
        select(DecisionPack)
        .where(DecisionPack.profile_id == business_id)
        .order_by(DecisionPack.created_at.desc())
    ).all()
    return {
        "business_id": business_id,
        "items": [
            {
                "pack_id": p.pack_id,
                "evaluation_id": p.decision_id,
                "pack_version": p.pack_version,
                "pack_sha256": p.pack_sha256,
                "pathway_tier": (p.pack_json.get("evaluation") or {}).get("pathway_tier"),
                "status": (p.pack_json.get("evaluation") or {}).get("status"),
                "is_stale": (p.pack_json.get("evaluation") or {}).get("is_stale"),
                "created_at": _iso_utc(p.created_at),
            }
            for p in packs
        ],
    }


def _load_verified_pack_or_raise(db: Session, *, pack_id: str, business_id: str, action: str) -> DecisionPack:
    try:
        return get_verified_decision_pack(db, pack_id=pack_id, business_id=business_id)
    except LookupError:
        raise HTTPException(status_code=404, detail={"error_code": "NOT_FOUND", "message": "Decision pack not found"})
    except PermissionError:
        raw_pack = db.get(DecisionPack, pack_id)
        if raw_pack is not None:
            log_audit_event(
                db,
                profile_id=raw_pack.profile_id,
                event_type="DECISION_PACK_ACCESS_DENIED",
                actor="user",
                payload={"pack_id": pack_id, "action": action, "attempted_business_id": business_id},
            )
            db.commit()
        raise HTTPException(
            status_code=403,
            detail={"error_code": "FORBIDDEN", "message": "Access denied for this business_id."},
        )
    except ValueError:
        raw_pack = db.get(DecisionPack, pack_id)
        if raw_pack is not None:
            log_audit_event(
                db,
                profile_id=raw_pack.profile_id,
                event_type="DECISION_PACK_INTEGRITY_FAILED",
                actor="system",
                payload={"pack_id": pack_id, "action": action},
            )
            db.commit()
        raise HTTPException(
            status_code=409,
            detail={"error_code": "INTEGRITY_ERROR", "message": "Decision pack SHA-256 integrity verification failed."},
        )


@router.get("/decision-packs/{pack_id}")
def get_decision_pack(pack_id: str, business_id: str, db: Session = Depends(get_db)) -> dict[str, Any]:
    pack = _load_verified_pack_or_raise(db, pack_id=pack_id, business_id=business_id, action="read")
    return _serialize_pack_response(pack)


@router.get("/decision-packs/{pack_id}/export/json")
def export_decision_pack_json(pack_id: str, business_id: str, db: Session = Depends(get_db)) -> Response:
    pack = _load_verified_pack_or_raise(db, pack_id=pack_id, business_id=business_id, action="export_json")

    payload = _serialize_pack_response(pack)
    log_audit_event(
        db,
        profile_id=pack.profile_id,
        event_type="DECISION_PACK_EXPORTED",
        actor="user",
        payload={
            "pack_id": pack.pack_id,
            "decision_id": pack.decision_id,
            "format": "json",
            "pack_sha256": pack.pack_sha256,
        },
    )
    db.commit()
    return Response(
        content=json.dumps(payload, indent=2, ensure_ascii=False).encode("utf-8"),
        media_type="application/json",
        headers={
            "Content-Disposition": f'attachment; filename="decision-pack-{pack.pack_id}.json"',
            "X-Pack-SHA256": pack.pack_sha256,
            "X-Pack-Version": pack.pack_version,
        },
    )


@router.get("/decision-packs/{pack_id}/export/pdf")
def export_decision_pack_pdf(pack_id: str, business_id: str, db: Session = Depends(get_db)) -> Response:
    pack = _load_verified_pack_or_raise(db, pack_id=pack_id, business_id=business_id, action="export_pdf")

    try:
        pdf_bytes = render_decision_pack_pdf(pack)
    except RuntimeError:
        raise HTTPException(
            status_code=503,
            detail={"error_code": "PDF_FONT_UNAVAILABLE", "message": "Unicode PDF font unavailable for multilingual rendering."},
        )
    log_audit_event(
        db,
        profile_id=pack.profile_id,
        event_type="DECISION_PACK_EXPORTED",
        actor="user",
        payload={
            "pack_id": pack.pack_id,
            "decision_id": pack.decision_id,
            "format": "pdf",
            "pack_sha256": pack.pack_sha256,
        },
    )
    db.commit()
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="decision-pack-{pack.pack_id}.pdf"',
            "X-Pack-SHA256": pack.pack_sha256,
            "X-Pack-Version": pack.pack_version,
        },
    )
