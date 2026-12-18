# PHASE_6_1_1_2_SCOPE.md — REGULENS (Phase 6.1.1.2)

**Date:** 18 December 2026  
**Baseline:** Phase 6.1.1 (`82 passed, 0 failed`)  
**Scope:** Focused security remediation for two audit findings only:
1. **P1:** `ProcessLocalRateLimiter` saturation eviction allowing active client counter reset (`backend/app/core/security.py`).
2. **P2:** Production CORS validation accepting malformed origins with credentials and invalid ports (`backend/app/core/config.py`).

SQLite rollback, Nginx TLS, regulatory rules, and deferred items remain untouched.
