# HEALTH_CHECK_AND_STARTUP_DESIGN.md — REGULENS (Phase 6)

**Date:** 18 December 2026  
**Implementation:** `backend/app/main.py`

## 1. Startup & Shutdown
- FastAPI `lifespan` initializes SQLAlchemy tables (`Base.metadata.create_all`) and idempotently seeds the regulatory corpus (`init_db_and_seed`).
- Shutdown cleanly closes pooled connections via SQLAlchemy session context managers.

## 2. Health Endpoints
- **`GET /health/live`:** Returns `200 {"status": "alive"}` with zero DB/corpus overhead.
- **`GET /health/ready`:**
  - Checks DB connectivity (`SELECT 1`) and verifies all 18 tables exist (`database: "ok" | "unavailable"`).
  - Loads `sources_2026.json` and verifies SHA-256 hashes (`corpus: "ok" | "unavailable"`).
  - Returns `200 {"status": "ready", "checks": {"database": "ok", "corpus": "ok"}}` or `503 {"status": "not_ready", ...}` without exposing secrets, stack traces, or file paths.
  - Tested in `tests/test_phase6_operational.py`.
