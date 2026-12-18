"""Immutable audit logger with automatic PII masking (Aadhaar, PAN, phone, email)."""

import re
from typing import Any

from sqlalchemy.orm import Session

from backend.app.db.models import AuditEvent

_AADHAAR_RE = re.compile(r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b")
_PAN_RE = re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b")
_PHONE_RE = re.compile(r"\b(?:\+91[\s-]?)?[6-9]\d{9}\b")
_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")


def mask_pii_text(text: str) -> str:
    """Mask Aadhaar, PAN, Indian phone numbers, and emails in text."""
    text = _AADHAAR_RE.sub("XXXX-XXXX-XXXX", text)
    text = _PAN_RE.sub("XXXXX0000X", text)
    text = _PHONE_RE.sub("XXXXXX0000", text)
    text = _EMAIL_RE.sub("***@***.***", text)
    return text


def mask_pii_payload(obj: Any) -> Any:
    """Recursively mask PII strings inside dict/list payloads."""
    if isinstance(obj, str):
        return mask_pii_text(obj)
    if isinstance(obj, list):
        return [mask_pii_payload(item) for item in obj]
    if isinstance(obj, dict):
        return {k: mask_pii_payload(v) for k, v in obj.items()}
    return obj


def log_audit_event(
    db: Session,
    *,
    profile_id: str,
    event_type: str,
    actor: str,
    payload: dict[str, Any],
) -> AuditEvent:
    """Append an immutable, PII-masked audit event."""
    evt = AuditEvent(
        profile_id=profile_id,
        event_type=event_type,
        actor=actor,
        payload_masked=mask_pii_payload(payload),
    )
    db.add(evt)
    db.flush()
    return evt
