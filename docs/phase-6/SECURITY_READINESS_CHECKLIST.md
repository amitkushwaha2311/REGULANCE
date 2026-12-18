# SECURITY_READINESS_CHECKLIST.md — REGULENS (Phase 6)

**Date:** 18 December 2026  

| Control | Status | Evidence / Notes |
| :--- | :--- | :--- |
| HTTPS / TLS Edge | **TEMPLATE READY** | `deploy/nginx_upload_limits.conf.example` (or Cloudflare/Render TLS) |
| CORS Restriction | **IMPLEMENTED** | `CORSMiddleware` in `main.py`; wildcard `*` rejected in `production` |
| Secrets via Env Only | **VERIFIED** | `.env` absent from repo; `.env.example` has blank keys |
| SQL Injection Protection | **VERIFIED** | SQLAlchemy 2.0 parameterized ORM queries only |
| Upload Size, MIME, Magic Bytes, Path Traversal | **VERIFIED** | `uploads.py`, `document_service.py` (`test_phase5_1_upload_security.py`) |
| Prompt-Injection Sanitization | **VERIFIED** | `sanitize_untrusted_text()` in `document_service.py` |
| Security Headers (`nosniff`, `DENY`, `no-referrer`) | **IMPLEMENTED** | `main.py` middleware (`test_health_live_and_security_headers`) |
| Audit Log PII Masking | **VERIFIED** | `audit.py` + `logging.py` (`test_structured_log_masks_pii`) |
| Reverse-Proxy Rate Limiting | **TEMPLATE READY** | `limit_req_zone` (`60r/m`) in `deploy/nginx_upload_limits.conf.example` |
| Non-Official Disclaimer | **VERIFIED** | Enforced in `mock_escalation_service.py` |
