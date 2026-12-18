# PHASE_6_1_PROXY_AND_RATE_LIMITING.md — REGULENS (Phase 6.1)

**Date:** 18 December 2026  

- **Implemented:** Created `backend/app/core/security.py` (`is_trusted_proxy`, `resolve_client_ip`, `ProcessLocalRateLimiter`) and wired it into `backend/app/main.py` middleware for `/api/v1/*`. Untrusted `X-Forwarded-For` headers are ignored; exceeded limits return HTTP `429` with `Retry-After`.
- **Limitation (Documented):** `ProcessLocalRateLimiter` is **process-local** (suitable for single-worker `--workers 1` SQLite); multi-worker deployments must enforce shared limits at Nginx/edge (`deploy/nginx.conf.example`).
- **Tested:** Trusted proxy IP resolution, untrusted spoofed header rejection, HTTP `429` + `Retry-After`, and invalid CIDR/rate-limit config rejection (`tests/test_phase6_1_remediations.py`).
