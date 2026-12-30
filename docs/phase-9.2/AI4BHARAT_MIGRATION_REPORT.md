# REGULENS — Phase 9.2: AI4Bharat Provider Migration Report

**Date:** 2026-12-21  
**Branch:** `feature/frontend-task-9-gp-replication`  
**Scope:** Backend & Configuration ONLY (no frontend, regulatory rule engine, corpus, or deployment changes).

---

## 1. Implementation Summary

Replaced runtime BHASHINI provider dependencies with configurable AI4Bharat-compatible HTTP adapters while preserving `ASRProvider`, `TranslationProvider`, and `TTSProvider` protocols, all 6 supported languages (`hi`, `gu`, `en`, `mr`, `bn`, `ta`), deterministic rule-engine invariants, `UQ-01` fail-closed behavior, and honest offline fallbacks.

### Changed Files
- [.env.example](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/.env.example) — Replaced `BHASHINI_*` template variables with `AI4BHARAT_ASR_URL`, `AI4BHARAT_NMT_URL`, `AI4BHARAT_TTS_URL`, `AI4BHARAT_API_TOKEN`, and `AI4BHARAT_TIMEOUT_SECONDS`.
- [config.py](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/backend/app/core/config.py) — Replaced `bhashini_*` settings with `ai4bharat_asr_url`, `ai4bharat_nmt_url`, `ai4bharat_tts_url`, `ai4bharat_api_token`, and `ai4bharat_timeout_seconds`.
- [providers.py](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/backend/app/language/providers.py) — Implemented `AI4BharatASRProvider` (`hi`, `gu`, `mr`, `bn`, `ta`; honest `UNSUPPORTED_PROVIDER_LANGUAGE` fallback for `en`), `AI4BharatTranslationProvider` (all 6 languages via `<-> en`), and `AI4BharatTTSProvider` (`hi`, `gu`, `mr`, `bn`, `ta`; optional).
- [service.py](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/backend/app/language/service.py) — Replaced `is_bhashini_configured()` with `is_ai4bharat_configured()` and wired default provider factories to AI4Bharat adapters.
- [test_voice_conversational_pipeline.py](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/tests/test_voice_conversational_pipeline.py) — Added `MockTransport` tests for AI4Bharat ASR/NMT/TTS success, English ASR fallback, missing configuration, HTTP errors, timeouts, and malformed payloads.

---

## 2. Environment Configuration Guide

| Variable | Default | Description |
|---|---|---|
| `AI4BHARAT_ASR_URL` | `""` | Optional HTTP endpoint for IndicConformer ASR (`hi`, `gu`, `mr`, `bn`, `ta`). Blank = honest text-only fallback. |
| `AI4BHARAT_NMT_URL` | `""` | Optional HTTP endpoint for IndicTrans2 translation. Blank = honest pass-through fallback. |
| `AI4BHARAT_TTS_URL` | `""` | Optional HTTP endpoint for Indic-TTS synthesis (`hi`, `gu`, `mr`, `bn`, `ta`). Blank = `tts_available: false`. |
| `AI4BHARAT_API_TOKEN` | `""` | Optional Bearer token sent as `Authorization: Bearer <token>`. |
| `AI4BHARAT_TIMEOUT_SECONDS` | `5.0` | `httpx` request timeout in seconds. |

---

## 3. Provider Request / Response Contracts

- **ASR (`AI4BHARAT_ASR_URL`):**
  - Request: `POST` JSON `{"language": "hi|gu|mr|bn|ta", "audio_base64": "<base64>"}`
  - Expected Success JSON: `{"transcript": "<non-empty>", "confidence": 0.0..1.0}`
  - Fallback Codes: `UNSUPPORTED_PROVIDER_LANGUAGE` (e.g. `en`), `PROVIDER_NOT_CONFIGURED`, `PROVIDER_TIMEOUT`, `PROVIDER_UNAVAILABLE`
- **Translation (`AI4BHARAT_NMT_URL`):**
  - Request: `POST` JSON `{"text": "<text>", "source_lang": "<lang>", "target_lang": "<lang>"}`
  - Expected Success JSON: `{"translated_text": "<non-empty>"}`
  - Fallback Codes: `PROVIDER_NOT_CONFIGURED`, `PROVIDER_TIMEOUT`, `PROVIDER_UNAVAILABLE`
- **TTS (`AI4BHARAT_TTS_URL`):**
  - Request: `POST` JSON `{"text": "<text>", "language": "hi|gu|mr|bn|ta"}`
  - Expected Success JSON: `{"audio_base64": "<base64>"}`
  - Fallback Codes: `UNSUPPORTED_PROVIDER_LANGUAGE`, `PROVIDER_NOT_CONFIGURED`, `PROVIDER_TIMEOUT`, `PROVIDER_UNAVAILABLE`

---

## 4. Verification Results

- `python -m ruff check .`: `All checks passed!`
- `python -m compileall -q backend tests`: exit code `0`
- `python -m pytest -q`: `177 passed in 31.08s`
- `git diff --check`: exit code `0`

---

## 5. Known Limitations & Live-Inference Requirements

- AI4Bharat does not host a public free-tier inference API; live ASR/NMT/TTS requires deploying or provisioning compatible endpoints at `AI4BHARAT_ASR_URL`, `AI4BHARAT_NMT_URL`, and `AI4BHARAT_TTS_URL`.
- IndicConformer ASR (`AI4BharatASRProvider`) covers `hi`, `gu`, `mr`, `bn`, and `ta` only; `en` audio returns an honest `UNSUPPORTED_PROVIDER_LANGUAGE` fallback unless a separate English ASR provider is configured.
- Live inference has **not** been executed against external AI4Bharat servers; all provider tests use `httpx.MockTransport`.
