# REGRESSION_TEST_REPORT.md — REGULENS (Phase 6.1.1)

**Date:** 18 December 2026  
**Commands Executed:**
- `python -m pytest -v` → **82 passed, 0 failed** in `28.58s`
- `python -m ruff check .` → **All checks passed!**
- `python -m compileall -q backend tests` → **Exited 0**

| Suite | Count | Result |
| :--- | :--- | :--- |
| Existing Phase 1–6.1 Tests | 73 | **73 PASSED** |
| New Phase 6.1.1 Hotfix Tests (`tests/test_phase6_1_1_hotfix.py`) | 9 | **9 PASSED** |
| **Total** | **82** | **82 PASSED / 0 FAILED** |
| `nginx -t` runtime syntax check | — | **PENDING** (`nginx` not installed on Windows host) |
