# PHASE_6_1_1_SCOPE.md — REGULENS (Phase 6.1.1)

**Date:** 18 December 2026  
**Baseline:** Phase 6.1 (`73 passed, 0 failed`)  
**Scope:** Narrowly scoped critical reliability hotfix addressing 4 audit findings only:
1. SQLite restore rollback failure (`backend/app/db/backup.py`).
2. Nginx TLS configuration completeness (`deploy/nginx_upload_limits.conf.example`, `deploy/nginx.conf.example`).
3. Process-local rate limiter bounded memory lifecycle (`backend/app/core/security.py`).
4. Production CORS defaults hardening (`backend/app/core/config.py`, `.env.example`).

No frontend code, no deployment, no regulatory rule changes, and no Phase 7 work.
