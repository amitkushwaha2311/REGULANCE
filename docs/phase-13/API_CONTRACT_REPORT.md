# REGULENS — Phase 13 API Contract Report

**Date:** 2026-12-30

- Audited all `/api/v1/*` routes, Pydantic v2 request schemas (`backend/app/schemas/api.py`), status codes, and error envelopes (`NOT_FOUND` 404, `FORBIDDEN` 403, `CONFLICT` 409, `INTEGRITY_ERROR` 409, `VALIDATION_ERROR` 422, `PAYLOAD_TOO_LARGE` / `FILE_TOO_LARGE` 413, `PDF_FONT_UNAVAILABLE` 503).
- Preserved full backward compatibility across all Phase 4–12 endpoints.
