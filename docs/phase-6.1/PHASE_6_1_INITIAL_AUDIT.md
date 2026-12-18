# PHASE_6_1_INITIAL_AUDIT.md — REGULENS (Phase 6.1)

**Date:** 18 December 2026  
**Baseline:** `python -m pytest -q` → **62 passed, 0 failed** (`23.04s`) | `ruff 0.8.4` available | `nginx` binary not installed in environment.

## Inspected Locations & Verified Findings
1. **Nginx Configuration (`deploy/nginx_upload_limits.conf.example`):** Confirmed `limit_req_zone` was placed inside `server { ... }` (invalid Nginx context; must be in `http { ... }`).
2. **Corpus Loading & SHA-256 (`backend/app/corpus/loader.py`, `backend/app/corpus/sources_2026.json`):** Confirmed `load_corpus()` dynamically computed `sha256_hash` at runtime and `health_ready` compared it against `compute_source_hash(s)` on the same loaded dict—offering no trusted-manifest protection against file modification.
3. **Readiness Health Check (`backend/app/main.py`):** Confirmed `/health/ready` only returned `"ok"` / `"unavailable"`, without distinguishing `CORPUS_OK`, `CORPUS_MISSING`, `CORPUS_HASH_MISMATCH`, or `CORPUS_MANIFEST_INVALID`.
4. **Trusted Proxy Configuration (`backend/app/core/config.py`):** Confirmed `trusted_proxy_hosts` existed in `Settings` with zero runtime enforcement or CIDR/IP validation.
5. **Rate-Limit Configuration (`backend/app/core/config.py`):** Confirmed `rate_limit_rpm` existed in `Settings` with zero runtime enforcement or `429` / `Retry-After` middleware.
6. **Production Config Validation (`backend/app/core/config.py`):** Confirmed `validate_production_safety()` checked CORS & `DEBUG` log level, but did NOT reject SQLite on ephemeral storage in `production` or validate `trusted_proxy_hosts` / `rate_limit_rpm`.
7. **SQLite DB Selection (`backend/app/db/session.py`, `backend/app/core/config.py`):** Confirmed default `sqlite:///./regulens.db` with no `sqlite_persistent_mode` guard for `production`.
8. **SQLite Backup & Restore (`backend/app/db/backup.py`):** Confirmed `restore_sqlite_db()` wrote directly to `target_path` without staging/rollback or handling active destination failure recovery.
9. **Request Logging & PII Masking (`backend/app/core/logging.py`, `backend/app/main.py`):** Confirmed `request.url.path` was logged raw without path/filename/query sanitization.
