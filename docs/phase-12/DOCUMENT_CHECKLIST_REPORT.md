# REGULENS — Phase 12 Document Checklist Report

**Date:** 2026-12-30  
**Endpoints:** `POST /api/v1/documents`, `POST /api/v1/documents/{doc_record_id}/verify`, `GET /api/v1/documents/checklist/{business_id}`

- Added canonical `document_status` tracking (`REQUIRED`, `PROVIDED`, `VERIFIED`, `REJECTED`, `NOT_APPLICABLE`) alongside `checklist_state`, preserving `provision_ref` and `review_provenance`.
- Uploading a document sets `document_status="PROVIDED"` (never `VERIFIED` automatically); only an explicit reviewer call to `POST /api/v1/documents/{doc_record_id}/verify` transitions to `VERIFIED` or `REJECTED`.
