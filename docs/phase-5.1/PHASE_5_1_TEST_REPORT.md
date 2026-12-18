# PHASE_5_1_TEST_REPORT.md — REGULENS (Phase 5.1)

**Date:** 17 December 2026  
**Test File:** `tests/test_phase5_1_upload_security.py`  
**Command:** `python -m pytest -v`

## New Phase 5.1 Test Cases (14 Passed, 0 Failed)
1. `test_bounded_reader_stops_at_max_plus_one_and_closes` — Virtual 50 MB stream stops at `1025` bytes (`max_bytes + 1`) and calls `close()`. **PASSED**
2. `test_bounded_reader_accepts_exact_limit_and_closes` — Exact `1024` byte stream accepted and closed. **PASSED**
3. `test_empty_upload_rejected_422` — Empty PDF upload returns `422 EMPTY_FILE`. **PASSED**
4. `test_valid_upload_below_limit_accepted` — Valid PDF below 5 MB returns `201`. **PASSED**
5. `test_exact_limit_upload_accepted` — Valid PDF at exact `5242880` bytes returns `201`. **PASSED**
6. `test_limit_plus_one_byte_rejected_413` — PDF at `5242881` bytes returns `413 FILE_TOO_LARGE`. **PASSED**
7. `test_significantly_oversized_doc_and_audio_rejected_413` — Oversized doc and `10485761`-byte audio return `413`. **PASSED**
8–12. `test_mime_and_signature_matrix` (5 parametrized cases) — Valid PNG (`201`), empty MIME (`422`), `text/plain` (`422`), spoofed PDF header (`422`), PDF bytes with `image/png` (`422`). **5/5 PASSED**
13. `test_filename_sanitization_posix_windows_and_empty` — Normal, `../../etc/passwd`, `..\\..\\Windows\\System32\\evil.pdf`, `..`, `""`, `None`. **PASSED**
14. `test_missing_required_form_fields_returns_422` — Missing `business_id` returns `422 VALIDATION_ERROR`. **PASSED**
