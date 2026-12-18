# PHASE_6_CHANGELOG.md — REGULENS (Phase 6)

**Date:** 18 December 2026  

| File | Change |
| :--- | :--- |
| `backend/app/core/config.py` | Added `log_level`, `allowed_origins`, `trusted_proxy_hosts`, `rate_limit_rpm`, and `validate_production_safety()` validator. |
| `.env.example` | Updated template with new non-secret operational settings (`ALLOWED_ORIGINS`, `LOG_LEVEL`, etc.). |
| `backend/app/core/logging.py` | Created structured JSON logger (`format_structured_log`) with correlation IDs and PII masking. |
| `backend/app/db/backup.py` | Created online SQLite `backup_sqlite_db()` and `restore_sqlite_db()` with `PRAGMA integrity_check`. |
| `backend/app/main.py` | Added `/health/live`, `/health/ready`, CORS middleware, correlation-ID logging middleware, and security headers. |
| `deploy/nginx_upload_limits.conf.example` | Created reverse-proxy body-limit, timeout, and rate-limit template. |
| `deploy/Dockerfile.example` | Created non-root CPU-only container template. |
| `tests/test_phase6_operational.py` | Added 6 operational readiness tests (health, config validation, logging PII mask, SQLite backup/restore). |
| `docs/phase-6/*.md` | Created all 15 Phase 6 deliverables. |
