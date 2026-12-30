"""Mock Submission Preparation & Human Escalation service (non-official draft only)."""

from datetime import UTC, datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.db.models import BusinessFact, BusinessProfile, Clarification, Decision, Escalation, Evidence
from backend.app.engine.rule_engine import REQUIRED_FACT_KEYS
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


def build_mock_submission_package(
    db: Session,
    *,
    profile: BusinessProfile,
    checklist: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Generate Mock Form A / Form B package ONLY when READY_FOR_USER_REVIEW."""
    decision = db.scalar(
        select(Decision)
        .where(Decision.profile_id == profile.profile_id)
        .order_by(Decision.evaluated_at.desc())
        .limit(1)
    )
    resolved_checklist = checklist if checklist is not None else compute_document_checklist(db, profile=profile)
    has_esc = bool(
        decision
        and db.scalar(select(Escalation).where(Escalation.decision_id == decision.decision_id)) is not None
    )
    readiness = compute_readiness_state(decision, resolved_checklist, has_esc)

    if readiness != "READY_FOR_USER_REVIEW" or not decision:
        return {
            "readiness_state": readiness,
            "disclaimer": NON_OFFICIAL_DISCLAIMER,
            "mock_form_unlocked": False,
            "form_type": None,
            "draft_payload": None,
            "checklist": resolved_checklist,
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
        "checklist": resolved_checklist,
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


def build_structured_mock_application(db: Session, *, profile: BusinessProfile) -> dict[str, Any]:
    """Generate a structured non-official mock application strictly from confirmed facts and evidence."""
    decision = db.scalar(
        select(Decision)
        .where(Decision.profile_id == profile.profile_id)
        .order_by(Decision.evaluated_at.desc())
        .limit(1)
    )
    active_facts = db.scalars(
        select(BusinessFact).where(
            BusinessFact.profile_id == profile.profile_id,
            BusinessFact.is_active.is_(True),
        )
    ).all()
    confirmed_facts = [f for f in active_facts if f.user_confirmed]
    unconfirmed_facts = [f for f in active_facts if not f.user_confirmed]
    confirmed_map = {f.fact_key: f.value_json for f in confirmed_facts}

    checklist = compute_document_checklist(db, profile=profile)
    escalations = (
        db.scalars(select(Escalation).where(Escalation.decision_id == decision.decision_id)).all()
        if decision
        else []
    )
    open_or_blocking_esc = any(e.status != "CLOSED" for e in escalations)
    readiness = compute_readiness_state(decision, checklist, open_or_blocking_esc)

    missing_facts = sorted(k for k in REQUIRED_FACT_KEYS if confirmed_map.get(k) is None)
    uncertain_facts = [
        {"fact_id": f.fact_id, "fact_key": f.fact_key, "value": f.value_json, "confidence": f.confidence}
        for f in unconfirmed_facts
    ]

    evidences = (
        db.scalars(select(Evidence).where(Evidence.decision_id == decision.decision_id)).all()
        if decision
        else []
    )
    clarifications = (
        db.scalars(select(Clarification).where(Clarification.decision_id == decision.decision_id)).all()
        if decision
        else []
    )

    eligible_for_form = bool(decision and decision.status == "APPLICABLE" and evidences and not open_or_blocking_esc)
    form_type = None
    if eligible_for_form and decision:
        form_type = "FORM_A" if decision.pathway_tier == "BASIC" else "FORM_B"

    mapped_fields = (
        {
            "applicant_business_name": profile.business_name,
            "entity_type": confirmed_map.get("entity_type") or profile.entity_type,
            "operating_states": profile.operating_states,
            "primary_activity": profile.primary_activity,
            "kind_of_business": "Packaged Snacks Manufacturing (Cat 15.1 / 15.2)",
            "annual_turnover_inr": confirmed_map.get("annual_turnover_inr"),
            "daily_capacity_kg": confirmed_map.get("daily_capacity_kg"),
            "multi_state_operations": confirmed_map.get("multi_state_operations"),
            "import_export": confirmed_map.get("import_export"),
        }
        if eligible_for_form
        else None
    )

    return {
        "business_id": profile.profile_id,
        "disclaimer": NON_OFFICIAL_DISCLAIMER,
        "is_official_foscos_submission": False,
        "readiness_state": readiness,
        "evaluation_id": decision.decision_id if decision else None,
        "pathway_tier": decision.pathway_tier if decision else "NEEDS_CLARIFICATION",
        "evaluation_status": decision.status if decision else "UNRESOLVED",
        "form_type": form_type,
        "mock_form_unlocked": readiness == "READY_FOR_USER_REVIEW" and eligible_for_form,
        "mapped_fields": mapped_fields,
        "missing_facts": missing_facts,
        "uncertain_facts": uncertain_facts,
        "unconfirmed_fact_keys": sorted({f.fact_key for f in unconfirmed_facts}),
        "conflicts": [
            {
                "escalation_id": e.escalation_id,
                "trigger_type": e.trigger_type,
                "status": e.status,
                "summary": e.summary,
                "conflicting_source_ids": e.conflicting_source_ids or [],
            }
            for e in escalations
            if e.trigger_type == "CONFLICT"
        ],
        "clarifications": [
            {"clarification_id": c.clarification_id, "missing_fact_key": c.missing_fact_key}
            for c in clarifications
        ],
        "evidence_references": [
            {
                "evidence_id": ev.evidence_id,
                "rule_id": ev.rule_id,
                "source_id": ev.source_id,
                "source_version_id": ev.source_version_id,
                "provision_id": ev.provision_id,
            }
            for ev in evidences
        ],
        "document_checklist": checklist,
    }


def update_escalation_workflow(
    db: Session,
    *,
    escalation: Escalation,
    new_status: str,
    assigned_reviewer: str | None = None,
    resolution_notes: str | None = None,
    resolution_evidence: list[str] | None = None,
) -> Escalation:
    """Update escalation status with evidence checks and non-bypassable UQ-01 protection."""
    valid_transitions = {
        "OPEN": {"OPEN", "UNDER_REVIEW", "RESOLVED", "CLOSED"},
        "UNDER_REVIEW": {"UNDER_REVIEW", "RESOLVED", "CLOSED"},
        "RESOLVED": {"RESOLVED", "CLOSED"},
        "CLOSED": {"CLOSED"},
    }
    if new_status not in valid_transitions.get(escalation.status, set()):
        raise ValueError("INVALID_STATUS_TRANSITION")

    is_uq01_conflict = escalation.trigger_type == "CONFLICT" and (
        "UQ-01" in escalation.summary or set(escalation.conflicting_source_ids or []) >= {"SRC-01", "SRC-02"}
    )
    if new_status == "RESOLVED":
        if is_uq01_conflict:
            raise PermissionError("NON_BYPASSABLE_UQ01")
        if not resolution_evidence or not (resolution_notes and resolution_notes.strip()):
            raise ValueError("RESOLUTION_EVIDENCE_REQUIRED")
        escalation.resolved_at = datetime.now(UTC)

    if assigned_reviewer is not None:
        escalation.assigned_reviewer = assigned_reviewer
    if resolution_notes is not None:
        escalation.resolution_notes = resolution_notes
    if resolution_evidence is not None:
        escalation.resolution_evidence = resolution_evidence
    escalation.status = new_status

    log_audit_event(
        db,
        profile_id=escalation.profile_id,
        event_type="ESCALATION_UPDATED",
        actor=assigned_reviewer or "reviewer",
        payload={
            "escalation_id": escalation.escalation_id,
            "status": new_status,
            "has_evidence": bool(escalation.resolution_evidence),
        },
    )
    db.commit()
    return escalation
