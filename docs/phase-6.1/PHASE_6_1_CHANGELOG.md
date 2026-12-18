# PHASE_6_1_CHANGELOG.md — REGULENS (Phase 6.1)

**Date:** 18 December 2026  

| File | Change |
| :--- | :--- |
| `deploy/nginx.conf.example` | Created main Nginx `http` context with `limit_req_zone` and `server_tokens off`. |
| `deploy/nginx_upload_limits.conf.example` | Removed invalid `limit_req_zone` from `server {}`; added `limit_req_status 429` and edge `X-Forwarded-For $remote_addr`. |
| `backend/app/corpus/manifest.json` | Created trusted version-controlled SHA-256 manifest for `sources_2026.json` and `SRC-01`–`SRC-09`. |
| `backend/app/corpus/loader.py` | Implemented `verify_corpus_against_manifest()` returning `CORPUS_OK/MISSING/HASH_MISMATCH/MANIFEST_INVALID`. |
| `backend/app/core/config.py` & `.env.example` | Added `sqlite_persistent_mode`, CIDR validation for `trusted_proxy_hosts`, `rate_limit_rpm >= 1`, and production SQLite guard. |
| `backend/app/core/security.py` | Implemented `is_trusted_proxy`, `resolve_client_ip`, and `ProcessLocalRateLimiter`. |
| `backend/app/core/logging.py` | Added `sanitize_log_target()` redacting sensitive query params & PII in paths. |
| `backend/app/db/backup.py` | Hardened staged online backup and failure-safe atomic restore with rollback & temp cleanup. |
| `backend/app/main.py` | Wired proxy trust, rate limiter (`429` + `Retry-After`), sanitized request logging, and manifest-verified `/health/ready`. |
| `tests/test_phase6_1_remediations.py`, `test_phase6_operational.py` | Added 11 Phase 6.1 regression tests and aligned health contract test; cleaned 4 unused imports across tests. |
