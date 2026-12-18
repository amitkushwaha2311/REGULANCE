# PHASE_5_1_SECURITY_FIX_REPORT.md — REGULENS (Phase 5.1)

**Date:** 17 December 2026  

## 1. Vulnerability & Root Cause
- **Vulnerability:** Unbounded `await file.read()` in `POST /api/v1/documents` and `await audio.read()` in `POST /api/v1/language/transcribe` allowed an oversized multipart upload to be buffered into memory before size enforcement occurred.
- **Additional Hardening:** Windows-style backslash traversal (`..\\..\\evil.pdf`) needed portable stripping independent of host OS, and zero-byte uploads needed explicit `EMPTY_FILE` rejection.

## 2. Security Implications & Fix
- Implemented `read_upload_bounded(upload, max_bytes, chunk_size=65536)` in `backend/app/core/uploads.py`.
- Reads in 64 KB bounded chunks and caps each read at `remaining_plus_one = (max_bytes + 1) - len(buffer)`, raising `UploadTooLargeError` immediately at `max_bytes + 1` bytes without reading the remainder of the stream.
- Releases `UploadFile` resources in a `finally: await upload.close()` block on both success and exception.
- Replaced OS-dependent `Path(file.filename).name` with portable `sanitize_filename()` handling both `/` and `\`.
- Rejected empty (`0` byte) document uploads with `422 EMPTY_FILE`.
