# PHASE_5_1_CHANGELOG.md — REGULENS (Phase 5.1)

**Date:** 17 December 2026  

| File | Change |
| :--- | :--- |
| `backend/app/core/uploads.py` | Created bounded chunked upload reader (`read_upload_bounded`, `UploadTooLargeError`) and portable `sanitize_filename`. |
| `backend/app/api/v1/routes.py` | Replaced unbounded `await file.read()` and `await audio.read()` with `read_upload_bounded`; used `sanitize_filename`. |
| `backend/app/services/document_service.py` | Added explicit `EMPTY_FILE` validation in `validate_upload_bytes`. |
| `tests/test_phase5_1_upload_security.py` | Added 14 regression tests covering bounded reading, size limits, MIME/signature matrix, filename traversal, and request validation. |
| `docs/phase-5.1/*.md` | Created all 7 Phase 5.1 documentation deliverables. |
