"""Evidence-backed decision pack builder and persistence service (deterministic, read-only over engine outputs)."""

import hashlib
import io
import json
import textwrap
from pathlib import Path
from typing import Any

from reportlab.lib.pagesizes import letter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.core.config import settings

from backend.app.db.models import (
    BusinessFact,
    BusinessProfile,
    Clarification,
    Decision,
    DecisionPack,
    Escalation,
    Evidence,
    LanguageInteraction,
    RegulatoryProvision,
    RegulatorySource,
    Rule,
    UserConfirmation,
)
from backend.app.engine.rule_engine import REQUIRED_FACT_KEYS, compute_facts_hash
from backend.app.language.service import LOW_CONFIDENCE_THRESHOLD
from backend.app.services.audit import log_audit_event
from backend.app.services.document_service import compute_document_checklist
from backend.app.services.mock_escalation_service import compute_readiness_state

DECISION_PACK_VERSION = "1.0.0"
DECISION_PACK_DISCLAIMER = (
    "NON-OFFICIAL EVIDENCE-BACKED DECISION PACK — FOR PREPARATION AND HUMAN REVIEW ONLY. "
    "NOT A GOVERNMENT SUBMISSION, LICENSING APPROVAL, OR LEGAL ADVICE."
)


def _compute_pack_sha256(payload: dict[str, Any]) -> str:
    canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def generate_and_persist_decision_pack(
    db: Session,
    *,
    profile: BusinessProfile,
    evaluation_id: str | None = None,
) -> DecisionPack:
    """Build a traceable decision pack from the latest (or specified) evaluation and persist it."""
    if evaluation_id:
        decision = db.get(Decision, evaluation_id)
        if not decision or decision.profile_id != profile.profile_id:
            raise LookupError("EVALUATION_NOT_FOUND")
    else:
        decision = db.scalar(
            select(Decision)
            .where(Decision.profile_id == profile.profile_id)
            .order_by(Decision.evaluated_at.desc())
            .limit(1)
        )
        if not decision:
            raise LookupError("NO_EVALUATION_AVAILABLE")

    active_facts = db.scalars(
        select(BusinessFact).where(
            BusinessFact.profile_id == profile.profile_id,
            BusinessFact.is_active.is_(True),
        )
    ).all()

    confirmed_rows = [f for f in active_facts if f.user_confirmed]
    unconfirmed_rows = [f for f in active_facts if not f.user_confirmed]

    current_confirmed_hash = compute_facts_hash({f.fact_key: f.value_json for f in confirmed_rows})
    is_stale = current_confirmed_hash != decision.normalized_facts_hash
    stale_reason = (
        "Confirmed business facts have changed since this evaluation was executed; re-evaluation is required."
        if is_stale
        else None
    )

    confirmed_fact_ids = [f.fact_id for f in confirmed_rows]
    latest_conf_by_fact: dict[str, UserConfirmation] = {}
    if confirmed_fact_ids:
        confs = db.scalars(
            select(UserConfirmation)
            .where(UserConfirmation.fact_id.in_(confirmed_fact_ids))
            .order_by(UserConfirmation.confirmed_at.asc())
        ).all()
        for conf in confs:
            latest_conf_by_fact[conf.fact_id] = conf

    interaction_ids = [f.interaction_id for f in confirmed_rows if f.interaction_id]
    interactions_by_id: dict[str, LanguageInteraction] = {}
    if interaction_ids:
        inters = db.scalars(
            select(LanguageInteraction).where(LanguageInteraction.interaction_id.in_(interaction_ids))
        ).all()
        interactions_by_id = {i.interaction_id: i for i in inters}

    confirmed_facts_payload = []
    for f in confirmed_rows:
        conf = latest_conf_by_fact.get(f.fact_id)
        inter = interactions_by_id.get(f.interaction_id) if f.interaction_id else None
        confirmed_facts_payload.append(
            {
                "fact_id": f.fact_id,
                "fact_key": f.fact_key,
                "value": f.value_json,
                "unit": f.unit,
                "confidence": f.confidence,
                "provenance": {
                    "interaction_id": f.interaction_id,
                    "original_lang": inter.original_lang if inter else None,
                    "raw_transcript": inter.raw_transcript if inter else None,
                    "translated_en": inter.translated_en if inter else None,
                    "confirmation_action": conf.action if conf else None,
                    "previous_value": conf.previous_value if (conf and conf.action == "CORRECT") else None,
                    "confirmed_at": conf.confirmed_at.isoformat() if conf else None,
                },
            }
        )

    uncertain_facts_payload = [
        {
            "fact_id": f.fact_id,
            "fact_key": f.fact_key,
            "value": f.value_json,
            "unit": f.unit,
            "confidence": f.confidence,
            "user_confirmed": f.user_confirmed,
            "reason": "UNCONFIRMED_DRAFT" if not f.user_confirmed else "LOW_CONFIDENCE",
            "interaction_id": f.interaction_id,
        }
        for f in active_facts
        if (not f.user_confirmed) or (f.confidence < LOW_CONFIDENCE_THRESHOLD)
    ]

    clarifications = db.scalars(
        select(Clarification).where(Clarification.decision_id == decision.decision_id)
    ).all()
    clarification_keys = {c.missing_fact_key for c in clarifications}
    missing_from_snapshot = {
        key
        for key in REQUIRED_FACT_KEYS
        if decision.fact_snapshot_json.get(key) is None
    }
    missing_facts = sorted(clarification_keys | missing_from_snapshot)

    clarifications_payload = [
        {
            "clarification_id": c.clarification_id,
            "missing_fact_key": c.missing_fact_key,
            "question_by_lang": c.question_by_lang,
            "resolved": c.resolved,
        }
        for c in clarifications
    ]

    evidences = db.scalars(
        select(Evidence).where(Evidence.decision_id == decision.decision_id)
    ).all()
    rules_by_id = {r.rule_id: r for r in db.scalars(select(Rule)).all()}
    sources_by_id = {s.source_id: s for s in db.scalars(select(RegulatorySource)).all()}
    provisions_by_id = {p.provision_id: p for p in db.scalars(select(RegulatoryProvision)).all()}

    evidence_refs = []
    rule_explanations = []
    conflicts = []
    evidence_gaps: list[dict[str, Any]] = []

    for ev in evidences:
        rule_row = rules_by_id.get(ev.rule_id)
        src_row = sources_by_id.get(ev.source_id)
        prov_row = provisions_by_id.get(ev.provision_id)

        evidence_refs.append(
            {
                "evidence_id": ev.evidence_id,
                "rule_id": ev.rule_id,
                "source_id": ev.source_id,
                "source_version_id": ev.source_version_id,
                "provision_id": ev.provision_id,
                "sha256_hash": ev.sha256_hash,
                "effective_date": ev.effective_date.isoformat(),
                "verification_status": ev.verification_status,
                "superseded_status": ev.superseded_status,
                "supporting_fact_ids": ev.supporting_fact_ids,
                "is_conflict_flag": ev.is_conflict_flag,
            }
        )
        rule_explanations.append(
            {
                "rule_id": ev.rule_id,
                "rule_name": rule_row.name if rule_row else ev.rule_id,
                "category": rule_row.category if rule_row else None,
                "priority": rule_row.priority if rule_row else None,
                "decision_effect": rule_row.decision_effect if rule_row else None,
                "individual_rule_version": decision.individual_rule_versions_json.get(ev.rule_id),
                "source_id": ev.source_id,
                "source_title": src_row.title if src_row else None,
                "source_version_id": ev.source_version_id,
                "doc_number": src_row.doc_number if src_row else None,
                "effective_date": ev.effective_date.isoformat(),
                "provision_id": ev.provision_id,
                "section_ref": prov_row.section_ref if prov_row else None,
                "text_summary": prov_row.text_summary if prov_row else None,
                "is_conflict_flag": ev.is_conflict_flag,
            }
        )
        if ev.is_conflict_flag:
            conflicts.append(
                {
                    "type": "REGULATORY_SOURCE_CONFLICT",
                    "rule_id": ev.rule_id,
                    "source_id": ev.source_id,
                    "provision_id": ev.provision_id,
                    "effective_date": ev.effective_date.isoformat(),
                    "resolution_status": "UNRESOLVED",
                }
            )
        if ev.verification_status != "VERIFIED" or ev.superseded_status in {"FUTURE", "SUPERSEDED"}:
            evidence_gaps.append(
                {
                    "gap_type": "SOURCE_VERIFICATION_GAP",
                    "source_id": ev.source_id,
                    "verification_status": ev.verification_status,
                    "superseded_status": ev.superseded_status,
                }
            )

    if decision.status == "APPLICABLE" and not evidences:
        evidence_gaps.append(
            {
                "gap_type": "MISSING_EVALUATION_EVIDENCE",
                "detail": "Applicable evaluation has no linked regulatory evidence records.",
            }
        )

    escalations = db.scalars(
        select(Escalation).where(Escalation.decision_id == decision.decision_id)
    ).all()
    escalations_payload = [
        {
            "escalation_id": esc.escalation_id,
            "trigger_type": esc.trigger_type,
            "summary": esc.summary,
            "conflicting_source_ids": esc.conflicting_source_ids or [],
            "recommended_authority": esc.recommended_authority,
        }
        for esc in escalations
    ]
    for esc in escalations:
        if esc.trigger_type == "CONFLICT":
            conflicts.append(
                {
                    "type": "ESCALATED_CONFLICT",
                    "escalation_id": esc.escalation_id,
                    "summary": esc.summary,
                    "conflicting_source_ids": esc.conflicting_source_ids or [],
                    "recommended_authority": esc.recommended_authority,
                    "resolution_status": "UNRESOLVED",
                }
            )

    checklist = compute_document_checklist(db, profile=profile)
    readiness_state = compute_readiness_state(decision, checklist, bool(escalations))
    for doc in checklist:
        if doc["requirement_applicability"] == "APPLICABLE" and doc.get("document_status") != "VERIFIED":
            evidence_gaps.append(
                {
                    "gap_type": "DOCUMENT_GAP",
                    "doc_id": doc["doc_id"],
                    "name": doc["name"],
                    "checklist_state": doc["checklist_state"],
                    "validity_status": doc["validity_status"],
                }
            )

    next_steps: list[str] = []
    if is_stale:
        next_steps.append("Re-run regulatory evaluation to reflect updated confirmed facts.")
    if unconfirmed_rows:
        next_steps.append("Review and explicitly confirm or correct draft unconfirmed facts.")
    if missing_facts:
        next_steps.append(f"Provide and confirm missing required facts: {', '.join(missing_facts)}.")
    if escalations_payload:
        next_steps.append("Escalate unresolved regulatory conflicts or out-of-scope triggers to the recommended FSSAI authority.")
    if any(g["gap_type"] == "DOCUMENT_GAP" for g in evidence_gaps):
        next_steps.append("Upload and verify outstanding mandatory/conditional documents for application readiness.")
    if not next_steps and decision.status == "APPLICABLE":
        next_steps.append("Review the non-official draft Form A/Form B preparation package prior to manual filing on FoSCoS.")

    pack_payload: dict[str, Any] = {
        "pack_version": DECISION_PACK_VERSION,
        "disclaimer": DECISION_PACK_DISCLAIMER,
        "business_profile": {
            "business_id": profile.profile_id,
            "business_name": profile.business_name,
            "entity_type": profile.entity_type,
            "operating_states": profile.operating_states,
            "primary_activity": profile.primary_activity,
            "preferred_lang": profile.preferred_lang,
        },
        "evaluation": {
            "evaluation_id": decision.decision_id,
            "pathway_tier": decision.pathway_tier,
            "status": decision.status,
            "rule_version_id": decision.rule_version_id,
            "rule_engine_version": decision.rule_engine_version,
            "effective_date_context": decision.effective_date_context.isoformat(),
            "evaluated_at": decision.evaluated_at.isoformat(),
            "normalized_facts_hash": decision.normalized_facts_hash,
            "is_stale": is_stale,
            "stale_reason": stale_reason,
            "source_versions": decision.source_versions_json,
            "individual_rule_versions": decision.individual_rule_versions_json,
        },
        "facts_summary": {
            "confirmed_facts": confirmed_facts_payload,
            "missing_facts": missing_facts,
            "uncertain_facts": uncertain_facts_payload,
            "clarifications": clarifications_payload,
        },
        "conflicts": conflicts,
        "rule_explanations": rule_explanations,
        "evidence_references": evidence_refs,
        "documents": {
            "readiness_state": readiness_state,
            "items": checklist,
        },
        "evidence_gaps": evidence_gaps,
        "escalations": escalations_payload,
        "next_steps": next_steps,
    }
    pack_sha256 = _compute_pack_sha256(pack_payload)

    existing_pack = db.scalar(
        select(DecisionPack)
        .where(
            DecisionPack.profile_id == profile.profile_id,
            DecisionPack.decision_id == decision.decision_id,
            DecisionPack.pack_sha256 == pack_sha256,
        )
        .order_by(DecisionPack.created_at.desc())
        .limit(1)
    )
    if existing_pack is not None:
        return existing_pack

    pack = DecisionPack(
        profile_id=profile.profile_id,
        decision_id=decision.decision_id,
        pack_version=DECISION_PACK_VERSION,
        normalized_facts_hash=decision.normalized_facts_hash,
        pack_sha256=pack_sha256,
        pack_json=pack_payload,
    )
    db.add(pack)
    db.flush()
    log_audit_event(
        db,
        profile_id=profile.profile_id,
        event_type="DECISION_PACK_CREATED",
        actor="system",
        payload={
            "pack_id": pack.pack_id,
            "decision_id": decision.decision_id,
            "pack_sha256": pack_sha256,
            "is_stale": is_stale,
            "pathway_tier": decision.pathway_tier,
        },
    )
    db.commit()
    return pack


def get_verified_decision_pack(
    db: Session,
    *,
    pack_id: str,
    business_id: str,
) -> DecisionPack:
    """Fetch a persisted DecisionPack, enforce business ownership, and verify SHA-256 integrity."""
    pack = db.get(DecisionPack, pack_id)
    if not pack:
        raise LookupError("DECISION_PACK_NOT_FOUND")
    if pack.profile_id != business_id:
        raise PermissionError("FORBIDDEN")
    if not isinstance(pack.pack_json, dict):
        raise ValueError("PACK_INTEGRITY_MISMATCH")

    recomputed = _compute_pack_sha256(pack.pack_json)
    eval_hash = (pack.pack_json.get("evaluation") or {}).get("normalized_facts_hash")
    if (
        recomputed != pack.pack_sha256
        or pack.normalized_facts_hash != eval_hash
        or pack.pack_version != pack.pack_json.get("pack_version")
    ):
        raise ValueError("PACK_INTEGRITY_MISMATCH")
    return pack


_DEFAULT_UNICODE_FONT_CANDIDATES = (
    r"C:\Windows\Fonts\Nirmala.ttc",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "/usr/share/fonts/opentype/noto/NotoSans-Regular.ttf",
)


def _resolve_unicode_font_name() -> tuple[str, TTFont]:
    """Load and register a Unicode TrueType font supporting English and Indian scripts."""
    configured = settings.pdf_unicode_font_path.strip()
    candidates = [configured] if configured else list(_DEFAULT_UNICODE_FONT_CANDIDATES)

    last_error: str | None = None
    for raw_path in candidates:
        if not raw_path:
            continue
        font_path = Path(raw_path)
        if not font_path.is_file():
            last_error = f"Font file not found: {raw_path}"
            continue
        try:
            font_name = f"RegulensUnicode_{abs(hash(str(font_path.resolve())))}"
            if font_name in pdfmetrics.getRegisteredFontNames():
                existing = pdfmetrics.getFont(font_name)
                if isinstance(existing, TTFont):
                    return font_name, existing
            kwargs: dict[str, Any] = {}
            if font_path.suffix.lower() == ".ttc":
                kwargs["subfontIndex"] = 0
            tt_font = TTFont(font_name, str(font_path), **kwargs)
            pdfmetrics.registerFont(tt_font)
            return font_name, tt_font
        except Exception as exc:
            last_error = f"{type(exc).__name__}: {exc}"

    raise RuntimeError(f"PDF_UNICODE_FONT_UNAVAILABLE: {last_error or 'No Unicode font configured or found.'}")


def _build_pdf_document(lines: list[str]) -> bytes:
    """Render a multi-page Unicode PDF 1.4 document using embedded TrueType font subsets."""
    font_name, _ = _resolve_unicode_font_name()
    lines_per_page = 46
    pages_lines = [lines[i : i + lines_per_page] for i in range(0, len(lines), lines_per_page)] or [["REGULENS Decision Pack"]]

    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=letter, pageCompression=0, pdfVersion=(1, 4))
    for page_lines in pages_lines:
        c.setFont(font_name, 9)
        y = 752
        for line in page_lines:
            c.drawString(42, y, line)
            y -= 14
        c.showPage()
    c.save()
    return buf.getvalue()


def render_decision_pack_pdf(pack: DecisionPack) -> bytes:
    """Render a verified persisted DecisionPack as a downloadable PDF."""
    data = pack.pack_json
    ev = data.get("evaluation") or {}
    prof = data.get("business_profile") or {}
    facts = data.get("facts_summary") or {}
    docs = data.get("documents") or {}

    lines: list[str] = []

    def add_wrapped(text: str, indent: str = "") -> None:
        wrapped = textwrap.wrap(text, width=92 - len(indent)) or [""]
        for w in wrapped:
            lines.append(f"{indent}{w}")

    add_wrapped("REGULENS - EVIDENCE-BACKED DECISION PACK")
    add_wrapped(f"Disclaimer: {data.get('disclaimer', DECISION_PACK_DISCLAIMER)}")
    add_wrapped(f"Pack ID: {pack.pack_id} | Version: {pack.pack_version} | Created: {pack.created_at.isoformat()}")
    add_wrapped(f"Evaluation ID: {pack.decision_id} | SHA-256: {pack.pack_sha256}")
    add_wrapped("-" * 88)

    add_wrapped("1. BUSINESS PROFILE")
    add_wrapped(
        f"Business ID: {prof.get('business_id')} | Name: {prof.get('business_name')} | Entity: {prof.get('entity_type')}",
        "  ",
    )
    add_wrapped(
        f"States: {', '.join(prof.get('operating_states') or [])} | Activity: {prof.get('primary_activity')} | Lang: {prof.get('preferred_lang')}",
        "  ",
    )

    add_wrapped("2. EVALUATION RESULT")
    add_wrapped(
        f"Pathway Tier: {ev.get('pathway_tier')} | Status: {ev.get('status')} | Rule Version: {ev.get('rule_version_id')}",
        "  ",
    )
    add_wrapped(
        f"Effective Date Context: {ev.get('effective_date_context')} | Stale: {ev.get('is_stale')}",
        "  ",
    )
    if ev.get("stale_reason"):
        add_wrapped(f"Stale Reason: {ev.get('stale_reason')}", "  ")

    add_wrapped("3. FACTS SUMMARY")
    add_wrapped(f"Confirmed Facts ({len(facts.get('confirmed_facts') or [])}):", "  ")
    for f in facts.get("confirmed_facts") or []:
        prov = f.get("provenance") or {}
        add_wrapped(
            f"- {f.get('fact_key')} = {f.get('value')} {f.get('unit') or ''} (action={prov.get('confirmation_action')}, interaction={prov.get('interaction_id')})",
            "    ",
        )
    add_wrapped(f"Missing Facts: {', '.join(facts.get('missing_facts') or []) or 'None'}", "  ")
    add_wrapped(f"Uncertain Facts ({len(facts.get('uncertain_facts') or [])}):", "  ")
    for u in facts.get("uncertain_facts") or []:
        add_wrapped(
            f"- {u.get('fact_key')} = {u.get('value')} (confirmed={u.get('user_confirmed')}, conf={u.get('confidence')}, reason={u.get('reason')})",
            "    ",
        )

    add_wrapped("4. UNRESOLVED CONFLICTS & ESCALATIONS")
    for c in data.get("conflicts") or []:
        add_wrapped(f"- [{c.get('resolution_status')}] {c.get('type')}: {c.get('summary') or c.get('rule_id')}", "  ")
    for esc in data.get("escalations") or []:
        add_wrapped(
            f"- Escalation ({esc.get('trigger_type')}): {esc.get('summary')} -> {esc.get('recommended_authority')}",
            "  ",
        )
    if not (data.get("conflicts") or data.get("escalations")):
        add_wrapped("None", "  ")

    add_wrapped("5. RULE EXPLANATIONS & TRACEABLE SOURCES")
    for r in data.get("rule_explanations") or []:
        add_wrapped(
            f"- {r.get('rule_id')} | Source: {r.get('source_id')} ({r.get('source_version_id')}) | Effective: {r.get('effective_date')} | Ref: {r.get('section_ref')}",
            "  ",
        )
    add_wrapped("   Evidence References:", "  ")
    for ev_ref in data.get("evidence_references") or []:
        add_wrapped(
            f"- {ev_ref.get('provision_id')} | {ev_ref.get('source_id')}@{ev_ref.get('source_version_id')} | status={ev_ref.get('verification_status')}/{ev_ref.get('superseded_status')} | conflict={ev_ref.get('is_conflict_flag')} | sha256={ev_ref.get('sha256_hash')}",
            "    ",
        )
    if not (data.get("evidence_references") or []):
        add_wrapped("None (No verified regulatory evidence linked)", "    ")

    add_wrapped("6. DOCUMENTS & EVIDENCE GAPS")
    add_wrapped(f"Readiness State: {docs.get('readiness_state')}", "  ")
    for gap in data.get("evidence_gaps") or []:
        add_wrapped(
            f"- {gap.get('gap_type')}: {gap.get('doc_id') or gap.get('source_id') or gap.get('detail')} ({gap.get('checklist_state') or gap.get('verification_status') or ''})",
            "  ",
        )

    add_wrapped("7. ACTIONABLE NEXT STEPS")
    for step in data.get("next_steps") or []:
        add_wrapped(f"- {step}", "  ")

    return _build_pdf_document(lines)
