# REGULENS — Phase 14 Known Limitations

**Date:** 2026-12-30

1. **External AI4Bharat Endpoints:** AI4Bharat does not host a public free-tier API; live ASR/NMT/TTS requires provisioning `AI4BHARAT_ASR_URL`, `AI4BHARAT_NMT_URL`, and `AI4BHARAT_TTS_URL`. In offline ₹0 mode, endpoints return honest fallback responses (`fallback_used=True`).
2. **English ASR Coverage:** `AI4BharatASRProvider` (`IndicConformer`) covers `hi`, `gu`, `mr`, `bn`, `ta` only; `en` audio returns `UNSUPPORTED_PROVIDER_LANGUAGE` unless a separate English ASR provider is configured.
3. **Unresolved Regulatory Conflict (`UQ-01`):** Schedule 1 (> 2 MT/day Central) vs revised 2026 turnover bands (<= ₹50 Cr Basic/State) remains intentionally unresolved and fails closed (`ESCALATE` / `UNRESOLVED`).
4. **No Official FoSCoS Submission:** Mock applications are non-official preparation drafts only; REGULENS never files with FoSCoS or claims FSSAI approval.
5. **Frontend & Deployment:** Frontend work and cloud deployment remain outside this backend milestone.

## Final Verification

- `python -m pytest -q`: `217 passed in 43.96s`
- `python -m ruff check .`: `All checks passed!`
- `python -m compileall -q backend tests`: exit code `0`
- `git diff --check`: exit code `0`
