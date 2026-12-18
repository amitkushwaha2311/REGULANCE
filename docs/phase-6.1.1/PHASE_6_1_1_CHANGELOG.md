# PHASE_6_1_1_CHANGELOG.md — REGULENS (Phase 6.1.1)

**Date:** 18 December 2026  

| File | Change |
| :--- | :--- |
| `backend/app/db/backup.py` | Redesigned `restore_sqlite_db()` with pre-restore snapshot preservation, staged rollback on post-replacement failure, and conditional snapshot cleanup. |
| `deploy/nginx_upload_limits.conf.example` | Added Option A TLS termination (`listen 443 ssl http2`, `ssl_certificate` / `ssl_certificate_key` placeholders, `TLSv1.2 TLSv1.3`, HTTP→HTTPS `301` redirect). |
| `backend/app/core/security.py` | Updated `ProcessLocalRateLimiter` to `OrderedDict` with `max_keys` cap, periodic expired-key pruning, and `active_key_count()`. |
| `backend/app/core/config.py` & `.env.example` | Added `allow_local_origins_in_production=False`, URL origin format validation, HTTPS requirement, and default localhost rejection in `production`. |
| `tests/test_phase6_1_1_hotfix.py` | Added 9 regression tests covering all 4 Phase 6.1.1 remediations. |
| `docs/phase-6.1.1/*.md` | Created all 10 Phase 6.1.1 deliverables. |
