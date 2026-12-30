# REGULENS — Phase 10.1 Six-Language Regression Report

**Date:** 2026-12-30  
**Branch:** `feature/frontend-task-9-gp-replication`  
**Languages Covered:** Hindi (`hi`), Gujarati (`gu`), English (`en`), Marathi (`mr`), Bengali (`bn`), Tamil (`ta`).

---

## 1. Verified Six-Language Behavior

- **Language Validation & Routing:** All six `LangCode` values are accepted by `/api/v1/businesses`, `/api/v1/language/intake`, `/api/v1/language/transcribe`, `/api/v1/language/translate`, and `/api/v1/language/synthesize`; unsupported codes (e.g., `fr`) return `422 VALIDATION_ERROR`.
- **Unicode & Provenance Preservation:** Native scripts for `hi`, `gu`, `mr`, `bn`, `ta`, and `en` are preserved in `LanguageInteraction.raw_transcript`, `BusinessFact` extraction/confirmation, `DecisionPack` JSON provenance, and ReportLab `ToUnicode`-embedded PDF exports (verified extractable without `?` corruption).
- **Honest Fallback Behavior:** When endpoints are unconfigured or unreachable, ASR returns `fallback_used=True, raw_transcript=""` (`PROVIDER_NOT_CONFIGURED` / `PROVIDER_TIMEOUT` / `PROVIDER_UNAVAILABLE`), NMT returns pass-through with `fallback_used=True`, and TTS returns `tts_available=False`.
- **English ASR Limitation:** `AI4BharatASRProvider` (`IndicConformer`) explicitly returns `UNSUPPORTED_PROVIDER_LANGUAGE` for `en` audio rather than claiming English ASR support.

## 2. Verification Results

- `python -m pytest -q`: `190 passed in 259.87s`
- `python -m ruff check .`: `All checks passed!`
- `python -m compileall -q backend tests`: exit code `0`
- `git diff --check`: exit code `0`
