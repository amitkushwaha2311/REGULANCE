# PHASE_6_1_1_2_CHANGELOG.md — REGULENS (Phase 6.1.1.2)

**Date:** 18 December 2026  

| File | Change |
| :--- | :--- |
| `backend/app/core/security.py` | Replaced active-key LRU eviction on saturation with fail-closed rejection (`(False, retry_after)`) and `_saturation_retry_after_locked()`. |
| `backend/app/core/config.py` | Added `validate_production_origin()` and `_is_valid_hostname()` rejecting credentials, invalid ports (`<1` / `>65535` / non-numeric), paths/queries, malformed IPv6, and non-HTTPS/local defaults in production. |
| `tests/test_phase6_1_1_hotfix.py` | Updated `hot_client` timestamp in `test_rate_limiter_expires_inactive_keys_and_bounds_memory` to `t=130.0` (after `t=62.0` flood expires) to align with fail-closed saturation. |
| `tests/test_phase6_1_1_2_security.py` | Added 24 regression tests (4 saturation/concurrency + 19 invalid CORS + 1 valid port/IPv6/dev). |
| `docs/phase-6.1.1.2/*.md` | Created all 9 Phase 6.1.1.2 deliverables. |
