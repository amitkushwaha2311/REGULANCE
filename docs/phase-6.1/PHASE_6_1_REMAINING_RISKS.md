# PHASE_6_1_REMAINING_RISKS.md — REGULENS (Phase 6.1)

**Date:** 18 December 2026  

- **Not Tested (Environmental):** Live `nginx -t` syntax validation could not run on Windows (`nginx` not installed); must be executed on target Linux host before enabling Nginx.
- **Process-Local Rate Limiter:** `ProcessLocalRateLimiter` protects a single Uvicorn worker; multi-worker deployments must enforce shared limits at Nginx/edge.
- **Deferred (Authorized Separately):** Frontend Task 9, live BHASHINI API credentials, cloud deployment, and `UQ-01` FSSAI regulatory clarification.
