# REGULENS — Known Limitations

1. **External AI4Bharat Endpoints:** AI4Bharat does not host a public free-tier API. Live ASR, NMT, and TTS require provisioning `AI4BHARAT_ASR_URL`, `AI4BHARAT_NMT_URL`, and `AI4BHARAT_TTS_URL`; offline mode returns honest fallbacks (`fallback_used=True`).
2. **English ASR Coverage:** `AI4BharatASRProvider` (`IndicConformer`) supports `hi`, `gu`, `mr`, `bn`, `ta` only; `en` audio returns `UNSUPPORTED_PROVIDER_LANGUAGE`.
3. **Production Database Concurrency:** Local validation uses SQLite (`PRAGMA foreign_keys=ON`); multi-worker PostgreSQL row locking is untested in the local suite.
4. **Unicode PDF Font Path:** Non-Windows deployments require `PDF_UNICODE_FONT_PATH` or Noto Sans installed; missing fonts fail safely with HTTP `503 PDF_FONT_UNAVAILABLE`.
5. **No Live FoSCoS Integration:** Mock Form A/B packages are non-official preparation drafts only.
