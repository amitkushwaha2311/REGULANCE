# REGULENS — Phase 14 Six-Language Evaluation

**Date:** 2026-12-30  
**Supported Languages:** Hindi (`hi`), Gujarati (`gu`), English (`en`), Marathi (`mr`), Bengali (`bn`), Tamil (`ta`).

| Dimension | Verified Behavior (Local / Mocked) | Limitations |
|---|---|---|
| **ASR Availability** | `AI4BharatASRProvider` supports `hi`, `gu`, `mr`, `bn`, `ta` over configurable `AI4BHARAT_ASR_URL`. Returns honest `PROVIDER_NOT_CONFIGURED` / `PROVIDER_TIMEOUT` / `PROVIDER_UNAVAILABLE` fallback when offline. | English (`en`) audio explicitly returns `UNSUPPORTED_PROVIDER_LANGUAGE` (`IndicConformer` covers IN-22). Live remote AI4Bharat accuracy is **not** measured without provisioned endpoints. |
| **Translation** | `AI4BharatTranslationProvider` supports `<lang> <-> en` via `AI4BHARAT_NMT_URL`; falls back honestly to pass-through (`fallback_used=True`) when unconfigured. | Live NMT BLEU/accuracy is unverified without an external endpoint. |
| **Confidence Handling** | `LOW_CONFIDENCE_THRESHOLD = 0.7` flags `low_confidence=True` on `/api/v1/language/intake` and marks low-confidence facts in `DecisionPack.facts_summary.uncertain_facts`. | Deterministic extractor uses regex/unit rules; complex phrasing relies on user confirmation/correction. |
| **Unicode Preservation** | Preserved end-to-end in `LanguageInteraction`, `BusinessFact`, `DecisionPack` JSON, and ReportLab `ToUnicode`-embedded PDF exports (verified extractable across all 6 languages). | Non-Windows deployments require `PDF_UNICODE_FONT_PATH` or Noto Sans installed. |
| **Fact Extraction & Confirmation** | Extracts turnover (lakh/crore -> INR), capacity (kg/MT -> kg/day), `import_export`, `marketplace_seller`, `multi_state_operations`, and nutraceutical claims as `user_confirmed=False` drafts; never guesses ambiguous ranges. | Requires explicit user confirmation (`POST /api/v1/facts/{id}/confirm`) before evaluation. |
