# REGULENS — Phase 8.2 Backend Voice & Conversational Fact Pipeline Report

**Date:** 2026-12-21  
**Branch:** `feature/frontend-task-9-gp-replication`  
**Status:** Audit & Remediation Completed (Local; Uncommitted)  
**Scope:** Backend ONLY (`backend/`, `tests/`, `docs/`). Frontend HTML/CSS/JS, regulatory rules, corpus, and deployment untouched.

---

## 1. Changed & Added Files

1. [providers.py](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/backend/app/language/providers.py) *(new)*
   - Defined `ASRProvider`, `TranslationProvider`, and `TTSProvider` `Protocol` interfaces.
   - Implemented `BhashiniASRProvider`, `BhashiniTranslationProvider`, and `BhashiniTTSProvider` using `httpx` with configurable `timeout_seconds`, credential checks, type-safe response validation (catching `AttributeError` and non-dict items), and honest fallbacks on unconfigured credentials (`PROVIDER_NOT_CONFIGURED`), timeouts (`PROVIDER_TIMEOUT`), or HTTP/malformed-payload errors (`PROVIDER_UNAVAILABLE`).
2. [service.py](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/backend/app/language/service.py)
   - Added `ALLOWED_AUDIO_MIME_TYPES`, `LOW_CONFIDENCE_THRESHOLD` (`0.7`), `validate_audio_bytes()` (empty check, 10 MB limit, MIME allowlist, magic-byte signature verification), and `extract_merged_candidates()`.
   - Wired `transcribe_audio_or_fallback`, `translate_text_or_fallback`, and `synthesize_speech_or_fallback` to the provider interfaces.
   - Expanded `_AMBIGUOUS_RANGE_RE` across English and Indian language connectors without guessing.
3. [config.py](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/backend/app/core/config.py)
   - Added `bhashini_timeout_seconds: float = 5.0` to `Settings`.
4. [api.py](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/backend/app/schemas/api.py)
   - Added `TranscriptIntakeRequest` (`business_id`, `lang`, `transcript`, `asr_confidence`, `interaction_id`).
5. [routes.py](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/backend/app/api/v1/routes.py)
   - Hardened `POST /api/v1/language/transcribe` with `validate_audio_bytes()` (`EMPTY_FILE`, `UNSUPPORTED_MEDIA_TYPE`, `MAGIC_BYTE_MISMATCH`, `PAYLOAD_TOO_LARGE`), English translation when non-empty ASR output is returned for non-English languages, and metadata-only `AUDIO_TRANSCRIPTION_ATTEMPTED` audit logging (no raw audio/transcript logged).
   - Added `POST /api/v1/language/intake` for 6-language transcript intake, honest translation, deterministic candidate extraction, draft `BusinessFact` persistence (`user_confirmed=False`, linked `interaction_id`, preserved `confidence`), `low_confidence` flagging, ownership check on `interaction_id`, and metadata-only `TRANSCRIPT_INTAKE_PROCESSED` audit logging.
   - Added `interaction_id` ownership validation in `POST /api/v1/businesses/{business_id}/facts` and older-active-fact deactivation in `POST /api/v1/facts/{fact_id}/correct`.
6. [test_voice_conversational_pipeline.py](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/tests/test_voice_conversational_pipeline.py) *(new)*
   - Added 18 regression tests covering all 6 languages (`hi`, `gu`, `en`, `mr`, `bn`, `ta`), unit normalization, ambiguous ranges, unsupported languages, low confidence, draft persistence, confirmation/correction (including deactivating older facts), unconfirmed-fact exclusion, `UQ-01` preservation, `interaction_id` ownership, provider unconfigured/timeout/HTTP-error/malformed-payload fallbacks, and audio upload security/privacy.

---

## 2. API Behavior

- **`POST /api/v1/language/intake`** *(new, HTTP 201)*:
  - Accepts `TranscriptIntakeRequest` (`business_id`, `lang`, `transcript`, optional `asr_confidence`, optional `interaction_id`).
  - Validates business and `interaction_id` ownership; persists `LanguageInteraction`; stores extracted candidates as draft `BusinessFact` rows (`user_confirmed=False`); returns `requires_confirmation: True`, `low_confidence`, and `candidate_facts`.
- **`POST /api/v1/language/transcribe`** *(hardened)*:
  - Enforces bounded reading (`read_upload_bounded`, 10 MB limit -> 413 `PAYLOAD_TOO_LARGE`) and `validate_audio_bytes()` (`EMPTY_FILE`, `UNSUPPORTED_MEDIA_TYPE`, `MAGIC_BYTE_MISMATCH` -> 422).
- **`POST /api/v1/businesses/{business_id}/facts`** & **`POST /api/v1/facts/{fact_id}/correct`**:
  - Enforces `interaction_id` ownership on fact creation and deactivates older active facts with the same `fact_key` on correction.

---

## 3. Verification Results

- `python -m ruff check .`: `All checks passed!`
- `python -m compileall -q backend tests`: exit code `0`
- `python -m pytest -q`: `166 passed in 20.93s` (148 existing + 18 new tests)
- `git diff --check`: exit code `0` (clean)
- Repository hygiene: Removed accidental empty root `package-lock.json` (`packages: {}`, no `package.json`).

---

## 4. Remaining Limitations & Exact Next Blocker

- **Remaining Limitations:**
  - Live BHASHINI ASR, NMT, and TTS integration is unverified against production servers because live credentials (`BHASHINI_USER_ID`, `BHASHINI_ULCA_API_KEY`, `BHASHINI_INFERENCE_API_KEY`) are not provisioned; unconfigured/offline calls return honest fallback responses (`fallback_used=True`).
  - `extract_candidate_facts_from_text()` uses deterministic regex/keyword extraction; phrasing outside those patterns relies on user review/manual entry.
- **Exact Next Blocker:**
  - Provisioning valid BHASHINI environment credentials (`BHASHINI_USER_ID`, `BHASHINI_ULCA_API_KEY`, `BHASHINI_INFERENCE_API_KEY`) to verify live ASR/NMT/TTS responses against the Dhruva pipeline endpoint.
