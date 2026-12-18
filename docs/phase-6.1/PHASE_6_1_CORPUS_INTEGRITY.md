# PHASE_6_1_CORPUS_INTEGRITY.md — REGULENS (Phase 6.1)

**Date:** 18 December 2026  

- **Implemented:** Created version-controlled trusted manifest `backend/app/corpus/manifest.json` (`file_sha256` + per-source hashes for `SRC-01`–`SRC-09`). Updated `backend/app/corpus/loader.py` (`verify_corpus_against_manifest()`) and `backend/app/main.py` (`/health/ready`) to return `CORPUS_OK`, `CORPUS_MISSING`, `CORPUS_HASH_MISMATCH`, or `CORPUS_MANIFEST_INVALID` (HTTP `503` on any non-OK status). Startup never overwrites `manifest.json`.
- **Tested:** Verified unmodified corpus, 1-byte modification, missing corpus, invalid manifest, unexpected source ID, and `/health/ready` 503 response (`tests/test_phase6_1_remediations.py`).
- **Maintenance Procedure:** After an authorized regulatory review, update `sources_2026.json`, explicitly regenerate `manifest.json` via controlled review, and commit both together.
