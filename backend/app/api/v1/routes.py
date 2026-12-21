"""FastAPI /api/v1/* routes strictly matching API_CONTRACT.md (zero hidden rule logic)."""

import json
from datetime import UTC, date, datetime
from typing import Any

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.core.uploads import UploadTooLargeError, read_upload_bounded, sanitize_filename

from backend.app.db.models import (
    BusinessFact,
    BusinessProfile,
    Clarification,
    Decision,
    Escalation,
    Evidence,
    LanguageInteraction,
    RegulatorySource,
    Rule,
    RuleVersion,
    UserConfirmation,
)
from backend.app.db.session import get_db
from backend.app.language.service import (
    SUPPORTED_LANGUAGES,
    synthesize_speech_or_fallback,
    transcribe_audio_or_fallback,
    translate_text_or_fallback,
)
from backend.app.schemas.api import (
    BusinessCreateRequest,
    BusinessPatchRequest,
    EscalationCreateRequest,
    EvaluationRequest,
    FactConfirmRequest,
    FactCorrectRequest,
    FactsCreateRequest,
    SynthesizeRequest,
    TranslateRequest,
)
from backend.app.services.audit import log_audit_event
from backend.app.services.document_service import compute_document_checklist, record_document_submission
from backend.app.services.evaluation_service import run_evaluation
from backend.app.services.mock_escalation_service import (
    build_mock_submission_package,
    compute_readiness_state,
    create_escalation,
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
    created = []
    for item in req.facts:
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
    db.commit()
    return {"facts": created}


@router.post("/facts/{fact_id}/confirm")
def confirm_fact(fact_id: str, _req: FactConfirmRequest, db: Session = Depends(get_db)) -> dict[str, Any]:
    fact = db.get(BusinessFact, fact_id)
    if not fact:
        raise HTTPException(status_code=404, detail={"error_code": "NOT_FOUND", "message": "Fact not found"})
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
    prev = fact.value_json
    fact.value_json = req.corrected_value
    if req.unit is not None:
        fact.unit = req.unit
    fact.user_confirmed = True
    db.add(UserConfirmation(fact_id=fact.fact_id, profile_id=fact.profile_id, action="CORRECT", previous_value=prev, confirmed_value=req.corrected_value))
    log_audit_event(db, profile_id=fact.profile_id, event_type="FACT_CORRECTED", actor="user", payload={"fact_id": fact_id, "fact_key": fact.fact_key})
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
        res = transcribe_audio_or_fallback(data, lang)
    except ValueError as exc:
        if str(exc) == "AUDIO_TOO_LARGE":
            raise HTTPException(status_code=413, detail={"error_code": "PAYLOAD_TOO_LARGE", "message": "Audio exceeds 10 MB limit"})
        raise HTTPException(status_code=422, detail={"error_code": "VALIDATION_ERROR", "message": str(exc)})
    inter = LanguageInteraction(
        profile_id=business_id,
        original_lang=lang,
        raw_transcript=res["raw_transcript"],
        translated_en=res["raw_transcript"],
        asr_confidence=res["confidence"],
        fallback_used=res["fallback_used"],
    )
    db.add(inter)
    db.commit()
    return {"interaction_id": inter.interaction_id, **res}


@router.post("/language/translate")
def language_translate(req: TranslateRequest) -> dict[str, Any]:
    return translate_text_or_fallback(req.text, req.source_lang, req.target_lang)


@router.post("/language/synthesize")
def language_synthesize(req: SynthesizeRequest) -> dict[str, Any]:
    return synthesize_speech_or_fallback(req.text, req.lang)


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
        "warnings": (rec.extracted_meta or {}).get("warnings", []),
    }


@router.get("/documents/checklist/{business_id}")
def get_checklist(business_id: str, db: Session = Depends(get_db)) -> dict[str, Any]:
    prof = _get_profile_or_404(db, business_id)
    checklist = compute_document_checklist(db, profile=prof)
    latest_dec = db.scalar(select(Decision).where(Decision.profile_id == business_id).order_by(Decision.evaluated_at.desc()).limit(1))
    has_esc = bool(latest_dec and db.scalar(select(Escalation).where(Escalation.decision_id == latest_dec.decision_id)) is not None)
    readiness = compute_readiness_state(latest_dec, checklist, has_esc)
    mock_pkg = build_mock_submission_package(db, profile=prof)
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
    return {"escalation_id": esc.escalation_id, "trigger_type": esc.trigger_type, "summary": esc.summary, "recommended_authority": esc.recommended_authority}


@router.get("/escalations/{escalation_id}")
def get_escalation(escalation_id: str, db: Session = Depends(get_db)) -> dict[str, Any]:
    esc = db.get(Escalation, escalation_id)
    if not esc:
        raise HTTPException(status_code=404, detail={"error_code": "NOT_FOUND", "message": "Escalation not found"})
    return {
        "escalation_id": esc.escalation_id,
        "business_id": esc.profile_id,
        "evaluation_id": esc.decision_id,
        "trigger_type": esc.trigger_type,
        "summary": esc.summary,
        "conflicting_source_ids": esc.conflicting_source_ids,
        "recommended_authority": esc.recommended_authority,
    }
