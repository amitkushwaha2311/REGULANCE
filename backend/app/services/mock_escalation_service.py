"""Mock Submission Preparation & Human Escalation service (non-official draft only)."""

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.db.models import BusinessProfile, Decision, Escalation
from backend.app.services.audit import log_audit_event
from backend.app.services.document_service import compute_document_checklist

NON_OFFICIAL_DISCLAIMER = (
    "NON-OFFICIAL DRAFT PREPARATION PACKAGE — NOT SUBMITTED TO FoSCoS OR APPROVED BY FSSAI."
)


def compute_readiness_state(decision: Decision | None, checklist: list[dict[str, Any]], has_escalation: bool) -> str:
    """Derive canonical readiness state matching MOCK_SUBMISSION_ESCALATION_DESIGN.md."""
    if has_escalation or (decision and decision.pathway_tier in {"ESCALATE", "BLOCKED"}):
        return "REQUIRES_HUMAN_ASSISTANCE"
    if not decision or decision.status == "UNRESOLVED":
        return "UNRESOLVED"
    states = {item["checklist_state"] for item in checklist}
    if "UNRESOLVED" in states:
        return "UNRESOLVED"
    if "MISSING" in states:
        return "INCOMPLETE"
    return "READY_FOR_USER_REVIEW"


def build_mock_submission_package(db: Session, *, profile: BusinessProfile) -> dict[str, Any]:
    """Generate Mock Form A / Form B package ONLY when READY_FOR_USER_REVIEW."""
    decision = db.scalar(
        select(Decision)
        .where(Decision.profile_id == profile.profile_id)
        .order_by(Decision.evaluated_at.desc())
        .limit(1)
    )
    checklist = compute_document_checklist(db, profile=profile)
    has_esc = bool(
        decision
        and db.scalar(select(Escalation).where(Escalation.decision_id == decision.decision_id)) is not None
    )
    readiness = compute_readiness_state(decision, checklist, has_esc)

    if readiness != "READY_FOR_USER_REVIEW" or not decision:
        return {
            "readiness_state": readiness,
            "disclaimer": NON_OFFICIAL_DISCLAIMER,
            "mock_form_unlocked": False,
            "form_type": None,
            "draft_payload": None,
            "checklist": checklist,
        }

    form_type = "FORM_A" if decision.pathway_tier == "BASIC" else "FORM_B"
    return {
        "readiness_state": readiness,
        "disclaimer": NON_OFFICIAL_DISCLAIMER,
        "mock_form_unlocked": True,
        "form_type": form_type,
        "draft_payload": {
            "applicant_business_name": profile.business_name,
            "entity_type": profile.entity_type,
            "operating_states": profile.operating_states,
            "kind_of_business": "Packaged Snacks Manufacturing (Cat 15.1 / 15.2)",
            "pathway_tier": decision.pathway_tier,
            "confirmed_facts": decision.fact_snapshot_json,
        },
        "checklist": checklist,
    }


def create_escalation(
    db: Session,
    *,
    profile: BusinessProfile,
    decision_id: str,
    trigger_type: str,
    summary: str,
    conflicting_source_ids: list[str] | None = None,
    recommended_authority: str = "State/Central FSSAI Licensing Authority or Food Safety Mitra",
) -> Escalation:
    """Persist a structured escalation brief with audit logging."""
    esc = Escalation(
        profile_id=profile.profile_id,
        decision_id=decision_id,
        trigger_type=trigger_type,
        summary=summary,
        conflicting_source_ids=conflicting_source_ids,
        recommended_authority=recommended_authority,
    )
    db.add(esc)
    db.flush()
    log_audit_event(
        db,
        profile_id=profile.profile_id,
        event_type="ESCALATION_CREATED",
        actor="system",
        payload={"escalation_id": esc.escalation_id, "trigger_type": trigger_type},
    )
    db.commit()
    return esc
