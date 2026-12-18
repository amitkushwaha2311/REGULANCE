# DEMO_OPERATIONS_RUNBOOK.md — REGULENS (Phase 6)

**Date:** 18 December 2026  

## 1. Pre-Demo Verification (Offline-Safe, ₹0 Cost)
1. **Verify Environment:** Copy `.env.example` → `.env` (leave `BHASHINI_*` blank for reliable text-only mode).
2. **Run Full Test Suite:** `python -m pytest -v` → confirm **62 passed, 0 failed**.
3. **Start Local Server:** `python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000`
4. **Verify Health:**
   - `GET http://127.0.0.1:8000/health/live` → `200 {"status": "alive"}`
   - `GET http://127.0.0.1:8000/health/ready` → `200 {"status": "ready", "checks": {"database": "ok", "corpus": "ok"}}`
5. **Execute 5 Demo Scenarios:** Run via Swagger UI (`/docs`) or `tests/test_task8_acceptance_scenarios.py` (never claims real FoSCoS filing or FSSAI approval).
6. **Reset Procedure:** Stop Uvicorn, delete local `regulens.db` (or restore from `backup_sqlite_db` snapshot), restart Uvicorn to re-seed cleanly.
