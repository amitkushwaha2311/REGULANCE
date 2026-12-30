# REGULENS — Phase 10.2 Failure Recovery Report

**Date:** 2026-12-30  
**Branch:** `feature/frontend-task-9-gp-replication`

---

## 1. Verified Protections

- **Transient Retry on Stateless Inference (`providers.py`):** `_BaseAI4BharatProvider._post_json` performs at most 1 retry (`max_retries=1`) strictly on transient network/gateway errors (`httpx.TimeoutException`, `httpx.ConnectError`, HTTP `502`/`503`/`504`). Non-transient `4xx` errors and malformed JSON payloads never retry and fall back immediately.
- **Bounded Responses & Strict Validation:** `max_response_bytes` (`RESPONSE_TOO_LARGE`), `MAX_TRANSCRIPT_CHARS`, `MAX_TRANSLATION_INPUT_CHARS`, finite non-boolean `confidence`, and `base64.b64decode(..., validate=True)` prevent corrupted provider payloads from entering the pipeline.
- **Honest Fallback & Engine Isolation:** Failed or unconfigured providers return structured `provider_error` codes (`PROVIDER_NOT_CONFIGURED`, `PROVIDER_TIMEOUT`, `PROVIDER_UNAVAILABLE`, `UNSUPPORTED_PROVIDER_LANGUAGE`) without fabricating transcripts, translations, or audio, and never alter deterministic FSSAI eligibility or `UQ-01`.

## 2. Untested Production Assumptions

- Live remote AI4Bharat server behavior under real network load, TLS termination, and external rate limits remains untested until compatible endpoints are provisioned.
