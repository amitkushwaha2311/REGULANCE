"""5-state Document Readiness Engine with magic-byte validation and mismatch detection."""

import re
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.db.models import (
    BusinessFact,
    BusinessProfile,
    Decision,
    DocumentRecord,
    RequiredDocument,
)
from backend.app.services.audit import log_audit_event

ALLOWED_MIME_SIGNATURES: dict[str, tuple[bytes, ...]] = {
    "application/pdf": (b"%PDF",),
    "image/png": (b"\x89PNG\r\n\x1a\n",),
    "image/jpeg": (b"\xff\xd8\xff",),
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": (b"PK\x03\x04",),
}

_INJECTION_PATTERNS = re.compile(
    r"(ignore\s+previous\s+instructions|system\s+prompt|you\s+are\s+now|override\s+rules)",
    re.IGNORECASE,
)


def validate_upload_bytes(content: bytes, declared_mime: str) -> tuple[bool, str | None]:
    """Validate file size, non-empty content, and magic bytes independent of filename extension."""
    if len(content) == 0:
        return False, "EMPTY_FILE"
    if len(content) > settings.max_doc_upload_bytes:
        return False, "FILE_TOO_LARGE"
    sigs = ALLOWED_MIME_SIGNATURES.get(declared_mime)
    if not sigs:
        return False, "UNSUPPORTED_MEDIA_TYPE"
    if not any(content.startswith(sig) for sig in sigs):
        return False, "MAGIC_BYTE_MISMATCH"
    return True, None


def sanitize_untrusted_text(raw_text: str) -> str:
    """Strip prompt-injection patterns from untrusted uploaded document text."""
    return _INJECTION_PATTERNS.sub("[SANITIZED_UNTRUSTED_TEXT]", raw_text)[:2000]


def derive_document_status(
    requirement_applicability: str,
    upload_presence: str,
    validity_status: str,
    review_decision: str | None = None,
) -> str:
    """Derive Phase 12 document status (REQUIRED, PROVIDED, VERIFIED, REJECTED, NOT_APPLICABLE)."""
    if requirement_applicability == "INAPPLICABLE":
        return "NOT_APPLICABLE"
    if validity_status in {"INVALID", "EXPIRED", "UNREADABLE", "MISMATCHED"} or review_decision == "REJECTED":
        return "REJECTED"
    if review_decision == "VERIFIED" and upload_presence != "NOT_UPLOADED":
        return "VERIFIED"
    if upload_presence in {"UPLOADED", "DECLARED_READY"}:
        return "PROVIDED"
    return "REQUIRED"


def derive_checklist_state(
    requirement_applicability: str,
    upload_presence: str,
    validity_status: str,
) -> str:
    """Canonical 5-state derivation matching DOCUMENT_ENGINE_DESIGN.md."""
    if requirement_applicability == "INAPPLICABLE":
        return "INAPPLICABLE"
    if requirement_applicability == "UNRESOLVED" or validity_status in {"UNREADABLE", "MISMATCHED"}:
        return "UNRESOLVED"
    if requirement_applicability == "CONDITIONAL":
        return "CONDITIONAL"
    if upload_presence == "NOT_UPLOADED" or validity_status in {"UNVERIFIED", "INVALID", "EXPIRED"}:
        return "MISSING"
    return "APPLICABLE"


def evaluate_requirement_applicability(
    doc: RequiredDocument,
    pathway_tier: str,
    decision_status: str,
    facts: dict[str, Any],
) -> str:
    """Determine regulatory applicability strictly from confirmed facts and pathway."""
    expr = doc.trigger_expr
    if expr.get("all_tiers"):
        return "APPLICABLE"

    if decision_status == "UNRESOLVED" or pathway_tier in {"NEEDS_CLARIFICATION", "ESCALATE", "BLOCKED"}:
        return "UNRESOLVED"

    tiers = expr.get("tier")
    if tiers and pathway_tier not in tiers:
        return "INAPPLICABLE"

    if "import_export" in expr:
        if facts.get("import_export") is True:
            return "APPLICABLE"
        if facts.get("import_export") is False:
            return "INAPPLICABLE"
        return "CONDITIONAL"

    if "entity_type" in expr:
        ent = facts.get("entity_type")
        if not ent:
            return "CONDITIONAL"
        return "APPLICABLE" if ent in expr["entity_type"] else "INAPPLICABLE"

    if "uses_water" in expr:
        uw = facts.get("uses_water")
        if uw is None:
            return "CONDITIONAL"
        return "APPLICABLE" if uw is True else "INAPPLICABLE"

    if expr.get("local_noc_required") == "CONDITIONAL":
        return "CONDITIONAL"

    return "APPLICABLE"


def compute_document_checklist(db: Session, *, profile: BusinessProfile) -> list[dict[str, Any]]:
    """Compute canonical 5-state checklist for all 14 RequiredDocuments."""
    latest_decision = db.scalar(
        select(Decision)
        .where(Decision.profile_id == profile.profile_id)
        .order_by(Decision.evaluated_at.desc())
        .limit(1)
    )
    pathway_tier = latest_decision.pathway_tier if latest_decision else "NEEDS_CLARIFICATION"
    decision_status = latest_decision.status if latest_decision else "UNRESOLVED"

    confirmed_rows = db.scalars(
        select(BusinessFact).where(
            BusinessFact.profile_id == profile.profile_id,
            BusinessFact.is_active.is_(True),
            BusinessFact.user_confirmed.is_(True),
        )
    ).all()
    facts = {r.fact_key: r.value_json for r in confirmed_rows}

    req_docs = db.scalars(select(RequiredDocument).order_by(RequiredDocument.doc_id)).all()
    existing_records = {
        r.doc_id: r
        for r in db.scalars(select(DocumentRecord).where(DocumentRecord.profile_id == profile.profile_id)).all()
    }

    checklist: list[dict[str, Any]] = []
    for doc in req_docs:
        app = evaluate_requirement_applicability(doc, pathway_tier, decision_status, facts)
        rec = existing_records.get(doc.doc_id)
        presence = rec.upload_presence if rec else "NOT_UPLOADED"
        validity = rec.validity_status if rec else "UNVERIFIED"

        # Statutory premises blocker check (Scenario 4: residential premises for Form B mfg)
        if doc.doc_id == "DOC-03" and facts.get("premises_type") == "RESIDENTIAL" and pathway_tier in {"STATE", "CENTRAL"}:
            app = "UNRESOLVED"

        state = derive_checklist_state(app, presence, validity)
        review_decision = (rec.extracted_meta or {}).get("review_decision") if rec else None
        doc_status = derive_document_status(app, presence, validity, review_decision=review_decision)
        checklist.append(
            {
                "doc_record_id": rec.doc_record_id if rec else None,
                "doc_id": doc.doc_id,
                "name": doc.name,
                "requirement_applicability": app,
                "upload_presence": presence,
                "validity_status": validity,
                "checklist_state": state,
                "document_status": doc_status,
                "provision_ref": doc.provision_id,
                "review_provenance": (rec.extracted_meta or {}).get("review_provenance") if rec else None,
                "warnings": (rec.extracted_meta or {}).get("warnings", []) if rec else [],
            }
        )
    return checklist


def record_document_submission(
    db: Session,
    *,
    profile: BusinessProfile,
    doc_id: str,
    declared_ready: bool,
    file_name: str | None = None,
    mime_type: str | None = None,
    content: bytes | None = None,
    extracted_meta: dict[str, Any] | None = None,
) -> DocumentRecord:
    """Persist upload/declaration and run mismatch/validity checks."""
    req_doc = db.get(RequiredDocument, doc_id)
    if not req_doc:
        raise ValueError(f"Unknown doc_id: {doc_id}")

    latest_decision = db.scalar(
        select(Decision)
        .where(Decision.profile_id == profile.profile_id)
        .order_by(Decision.evaluated_at.desc())
        .limit(1)
    )
    pathway_tier = latest_decision.pathway_tier if latest_decision else "NEEDS_CLARIFICATION"
    decision_status = latest_decision.status if latest_decision else "UNRESOLVED"

    confirmed_rows = db.scalars(
        select(BusinessFact).where(
            BusinessFact.profile_id == profile.profile_id,
            BusinessFact.is_active.is_(True),
            BusinessFact.user_confirmed.is_(True),
        )
    ).all()
    facts = {r.fact_key: r.value_json for r in confirmed_rows}
    app = evaluate_requirement_applicability(req_doc, pathway_tier, decision_status, facts)

    meta = dict(extracted_meta or {})
    warnings: list[str] = list(meta.get("warnings", []))
    presence = "UPLOADED" if content is not None else ("DECLARED_READY" if declared_ready else "NOT_UPLOADED")
    validity = "VALID" if (declared_ready or content is not None) else "UNVERIFIED"

    if content is not None:
        ok, err = validate_upload_bytes(content, mime_type or "")
        if not ok:
            raise ValueError(err or "INVALID_UPLOAD")

    if meta.get("is_expired") is True:
        validity = "EXPIRED"
        warnings.append("Document is expired and must be renewed.")

    if meta.get("unreadable") is True:
        validity = "UNREADABLE"
        warnings.append("Document unreadable; manual review required.")

    # Mismatch checks (capacity or entity_type)
    if doc_id == "DOC-07" and meta.get("machinery_capacity_kg_day") and facts.get("daily_capacity_kg"):
        if float(meta["machinery_capacity_kg_day"]) > float(facts["daily_capacity_kg"]):
            validity = "MISMATCHED"
            warnings.append(
                f"Machinery list total ({meta['machinery_capacity_kg_day']} kg/day) exceeds confirmed daily_capacity_kg ({facts['daily_capacity_kg']} kg/day)."
            )

    if meta.get("entity_type") and facts.get("entity_type") and meta["entity_type"] != facts["entity_type"]:
        validity = "MISMATCHED"
        warnings.append(f"Document entity_type ({meta['entity_type']}) mismatches confirmed entity_type ({facts['entity_type']}).")

    if doc_id == "DOC-08" and (meta.get("chemical_ok") is False or meta.get("bacteriological_ok") is False):
        validity = "INVALID"
        warnings.append("Water test report must cover both chemical and bacteriological potability.")

    meta["warnings"] = warnings
    state = derive_checklist_state(app, presence, validity)

    rec = db.scalar(
        select(DocumentRecord).where(
            DocumentRecord.profile_id == profile.profile_id,
            DocumentRecord.doc_id == doc_id,
        )
    )
    if rec:
        rec.requirement_applicability = app
        rec.upload_presence = presence
        rec.validity_status = validity
        rec.checklist_state = state
        rec.file_name = file_name
        rec.mime_type = mime_type
        rec.size_bytes = len(content) if content is not None else None
        rec.extracted_meta = meta
    else:
        rec = DocumentRecord(
            profile_id=profile.profile_id,
            doc_id=doc_id,
            requirement_applicability=app,
            upload_presence=presence,
            validity_status=validity,
            checklist_state=state,
            file_name=file_name,
            mime_type=mime_type,
            size_bytes=len(content) if content is not None else None,
            extracted_meta=meta,
            extraction_confidence=1.0 if presence != "NOT_UPLOADED" else None,
        )
        db.add(rec)

    log_audit_event(
        db,
        profile_id=profile.profile_id,
        event_type="DOCUMENT_UPDATED",
        actor="user",
        payload={"doc_id": doc_id, "checklist_state": state, "validity_status": validity},
    )
    db.commit()
    return rec


def review_document_record(
    db: Session,
    *,
    doc_record: DocumentRecord,
    decision: str,
    reviewer: str,
    notes: str | None = None,
) -> DocumentRecord:
    """Explicitly verify or reject an uploaded/provided document without auto-verifying on upload."""
    if doc_record.upload_presence == "NOT_UPLOADED":
        raise ValueError("DOCUMENT_NOT_PROVIDED")
    meta = dict(doc_record.extracted_meta or {})
    meta["review_decision"] = decision
    meta["review_provenance"] = {
        "reviewer": reviewer,
        "notes": notes,
        "decision": decision,
    }
    if decision == "REJECTED":
        doc_record.validity_status = "INVALID"
    doc_record.extracted_meta = meta
    doc_record.checklist_state = derive_checklist_state(
        doc_record.requirement_applicability,
        doc_record.upload_presence,
        doc_record.validity_status,
    )
    log_audit_event(
        db,
        profile_id=doc_record.profile_id,
        event_type="DOCUMENT_VERIFIED" if decision == "VERIFIED" else "DOCUMENT_REJECTED",
        actor=reviewer,
        payload={"doc_record_id": doc_record.doc_record_id, "doc_id": doc_record.doc_id, "decision": decision},
    )
    db.commit()
    return doc_record
