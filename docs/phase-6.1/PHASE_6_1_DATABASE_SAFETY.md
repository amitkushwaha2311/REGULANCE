# PHASE_6_1_DATABASE_SAFETY.md — REGULENS (Phase 6.1)

**Date:** 18 December 2026  

- **Implemented:** Updated `backend/app/core/config.py` (`Settings.validate_production_safety` + `sqlite_persistent_mode`) and `.env.example`. In `production`, SQLite is rejected unless `SQLITE_PERSISTENT_MODE=true` is explicitly set (and `:memory:` is always rejected in production), while `development` SQLite defaults remain unchanged.
- **Tested:** Ephemeral SQLite rejection in production, `:memory:` rejection in production, invalid scheme rejection, and PostgreSQL acceptance (`tests/test_phase6_1_remediations.py`).
- **Documented:** Local dev (`sqlite:///./regulens.db`), single-instance persistent disk (`SQLITE_PERSISTENT_MODE=true` + `--workers 1`), and cloud PostgreSQL (`DATABASE_URL=postgresql://...`).
