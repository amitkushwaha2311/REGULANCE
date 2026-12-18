# UPLOAD_INFRASTRUCTURE_SECURITY.md — REGULENS (Phase 6)

**Date:** 18 December 2026  
**Implementation:** `backend/app/core/uploads.py`, `deploy/nginx_upload_limits.conf.example`

## Defense-in-Depth Layer Distinction
1. **Reverse-Proxy Body Limits (`client_max_body_size 11m`):** Rejects oversized requests at the TLS/proxy edge *before* Python/Starlette sees them.
2. **Multipart Parser Buffering:** Starlette/`python-multipart` parses multipart form boundaries and spools files > 1 MB to `SpooledTemporaryFile`.
3. **FastAPI Upload Handling:** Receives `UploadFile` stream with `business_id` / `doc_id` form validation.
4. **Application-Level Bounded Reading (`read_upload_bounded`):** Reads at most `max_bytes + 1` bytes in 64 KB chunks (`5 MB` docs, `10 MB` audio), raises `413` immediately, closes `UploadFile` in `finally`, and strips POSIX/Windows path traversal (`sanitize_filename`).
- **Important Note:** Application-level bounded reading alone does not prevent Starlette from spooling before the route runs; therefore reverse-proxy `client_max_body_size` is required in production.
