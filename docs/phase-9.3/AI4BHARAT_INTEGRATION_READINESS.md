# REGULENS — Phase 9.3: AI4Bharat Provider Integration Readiness

**Date:** 2026-12-21  
**Branch:** `feature/frontend-task-9-gp-replication`  
**Scope:** Backend & Readiness ONLY (no frontend, regulatory thresholds, corpus, or deployment changes).

---

## 1. Implementation Summary

1. **Endpoint Configuration Validation ([config.py](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/backend/app/core/config.py), [.env.example](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/.env.example))**
   - Added `validate_provider_endpoint_url()` enforcing `http://`/`https://` schemes, rejecting whitespace, embedded URL credentials, query strings, fragments, and non-HTTPS remote endpoints in `production`.
   - Enforced `0.1 <= AI4BHARAT_TIMEOUT_SECONDS <= 60.0` and `AI4BHARAT_MAX_RESPONSE_BYTES >= 1024` (default `2097152` / 2 MB).
2. **Bounded Request/Response & Contract Hardening ([providers.py](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/backend/app/language/providers.py))**
   - Enforced `max_response_bytes` (`RESPONSE_TOO_LARGE` fallback), `MAX_TRANSCRIPT_CHARS` (`20000`), `MAX_TRANSLATION_INPUT_CHARS` (`10000`), finite non-boolean `confidence` validation, and strict `base64.b64decode(..., validate=True)` validation for TTS audio.
   - Added `check_provider_readiness()` returning safe scheme/host/status metadata without exposing `AI4BHARAT_API_TOKEN`.
3. **Safe Readiness Diagnostics ([routes.py](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/backend/app/api/v1/routes.py))**
   - Added `GET /api/v1/language/readiness?probe=false|true` returning per-provider configuration (`configured` vs `text_only_fallback`), supported languages, and optional safe reachability probing without leaking tokens, while preserving the exact `GET /health/ready` contract.

---

## 2. Exact HTTP Endpoint Contracts

| Capability | Env Var | Request JSON | Expected Success JSON | Honest Fallback `provider_error` Codes |
|---|---|---|---|---|
| **ASR** | `AI4BHARAT_ASR_URL` | `{"language": "hi\|gu\|mr\|bn\|ta", "audio_base64": "<b64>"}` | `{"transcript": "<str>", "confidence": 0.0..1.0}` | `UNSUPPORTED_PROVIDER_LANGUAGE` (`en`), `PROVIDER_NOT_CONFIGURED`, `RESPONSE_TOO_LARGE`, `PROVIDER_TIMEOUT`, `PROVIDER_UNAVAILABLE` |
| **NMT** | `AI4BHARAT_NMT_URL` | `{"text": "<str<=10000>", "source_lang": "<lang>", "target_lang": "<lang>"}` | `{"translated_text": "<str>"}` | `PROVIDER_NOT_CONFIGURED`, `INPUT_TOO_LARGE`, `RESPONSE_TOO_LARGE`, `PROVIDER_TIMEOUT`, `PROVIDER_UNAVAILABLE` |
| **TTS** | `AI4BHARAT_TTS_URL` | `{"text": "<str>", "language": "hi\|gu\|mr\|bn\|ta"}` | `{"audio_base64": "<valid-b64>"}` | `UNSUPPORTED_PROVIDER_LANGUAGE` (`en`), `PROVIDER_NOT_CONFIGURED`, `RESPONSE_TOO_LARGE`, `PROVIDER_TIMEOUT`, `PROVIDER_UNAVAILABLE` |

Optional Bearer token header: `Authorization: Bearer <AI4BHARAT_API_TOKEN>`.

---

## 3. Verification Results

- `python -m ruff check .`: `All checks passed!`
- `python -m compileall -q backend tests`: exit code `0`
- `python -m pytest -q`: `181 passed in 160.95s`
- `git diff --check`: exit code `0`

---

## 4. Limitations & Remaining Blockers

- **Limitations:** All integration tests run against `httpx.MockTransport` and a local `ThreadingHTTPServer`; no live AI4Bharat inference server is hosted or verified.
- **Remaining Blockers:** Provisioning compatible external AI4Bharat inference endpoints at `AI4BHARAT_ASR_URL`, `AI4BHARAT_NMT_URL`, and `AI4BHARAT_TTS_URL` for live voice/translation execution.
