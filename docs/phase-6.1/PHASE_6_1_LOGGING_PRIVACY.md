# PHASE_6_1_LOGGING_PRIVACY.md — REGULENS (Phase 6.1)

**Date:** 18 December 2026  

- **Implemented:** Updated `backend/app/core/logging.py` (`sanitize_log_target`) and `backend/app/main.py` middleware to sanitize URL paths, redact sensitive query keys (`token`, `api_key`, `password`, `email`, `phone`, `aadhaar`, `pan`, `cookie`, etc.) as `[REDACTED]`, and mask PII in messages. Request/response bodies, `Authorization`, `Cookie`, and raw filenames are never logged.
- **Tested:** Deliberate request with `Authorization`, `Cookie`, `token`, `email`, and `phone` query params verified absent from captured `regulens` logger output (`tests/test_phase6_1_remediations.py::test_logging_redacts_tokens_queries_pii_and_ignores_headers`).
