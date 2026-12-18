"""Structured JSON logging with correlation IDs, path/query redaction, and PII masking."""

import json
import logging
from datetime import UTC, datetime
from typing import Any
from urllib.parse import parse_qsl

from backend.app.services.audit import mask_pii_text

_SENSITIVE_QUERY_KEYS = {
    "token",
    "access_token",
    "api_key",
    "apikey",
    "key",
    "secret",
    "password",
    "auth",
    "authorization",
    "cookie",
    "email",
    "phone",
    "aadhaar",
    "pan",
}


def sanitize_log_target(path: str, query_string: str = "") -> str:
    """Sanitize URL path and redact sensitive query parameters for safe logging."""
    safe_path = mask_pii_text(path)
    if not query_string:
        return safe_path
    redacted_pairs = []
    for k, v in parse_qsl(query_string, keep_blank_values=True):
        if k.lower() in _SENSITIVE_QUERY_KEYS:
            redacted_pairs.append((k, "[REDACTED]"))
        else:
            redacted_pairs.append((k, mask_pii_text(v)))
    return f"{safe_path}?" + "&".join(f"{k}={v}" for k, v in redacted_pairs)


def format_structured_log(
    *,
    severity: str,
    correlation_id: str,
    route: str,
    method: str,
    status_code: int,
    duration_ms: float,
    message: str,
    query_string: str = "",
) -> str:
    """Format a safe JSON log line without secrets, tokens, headers, bodies, or unmasked PII."""
    record: dict[str, Any] = {
        "timestamp": datetime.now(UTC).isoformat(),
        "severity": severity,
        "correlation_id": correlation_id,
        "route": sanitize_log_target(route, query_string),
        "method": method,
        "status_code": status_code,
        "duration_ms": round(duration_ms, 2),
        "message": mask_pii_text(message),
    }
    return json.dumps(record, ensure_ascii=False)


def get_app_logger(level: str = "INFO") -> logging.Logger:
    logger = logging.getLogger("regulens")
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(message)s"))
        logger.addHandler(handler)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    return logger
