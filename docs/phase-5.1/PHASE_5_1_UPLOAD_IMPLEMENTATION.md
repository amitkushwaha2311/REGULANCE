# PHASE_5_1_UPLOAD_IMPLEMENTATION.md — REGULENS (Phase 5.1)

**Date:** 17 December 2026  

## 1. Files Created / Modified
- **Created:** `backend/app/core/uploads.py` (`UploadTooLargeError`, `read_upload_bounded`, `sanitize_filename`)
- **Modified:** `backend/app/api/v1/routes.py` (`upload_document` and `language_transcribe` updated to use `read_upload_bounded` and `sanitize_filename`, returning HTTP `413` on `UploadTooLargeError`)
- **Modified:** `backend/app/services/document_service.py` (added explicit `EMPTY_FILE` check in `validate_upload_bytes`)

## 2. Contract & Behaviour Preservation
- `POST /api/v1/documents`: Exact `5242880` byte valid PDF accepted (`201`); `5242881` bytes rejected (`413 FILE_TOO_LARGE`).
- `POST /api/v1/language/transcribe`: Exact `10485760` byte limit enforced during reading; `10485761` bytes rejected (`413 PAYLOAD_TOO_LARGE`).
- MIME, magic-byte signature (`%PDF`, `PNG`, `JPEG`, `PK`), prompt-injection sanitization, and all regulatory/rule-engine behaviors remain unchanged.
