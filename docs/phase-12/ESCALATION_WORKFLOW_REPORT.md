# REGULENS — Phase 12 Escalation Workflow Report

**Date:** 2026-12-30  
**Endpoints:** `POST /api/v1/escalations`, `GET /api/v1/businesses/{business_id}/escalations`, `GET /api/v1/escalations/{escalation_id}`, `PATCH /api/v1/escalations/{escalation_id}`

- Extended `Escalation` with `status` (`OPEN`, `UNDER_REVIEW`, `RESOLVED`, `CLOSED`), `assigned_reviewer`, `resolution_notes`, `resolution_evidence`, `updated_at`, and `resolved_at`.
- Transitioning to `RESOLVED` requires non-empty `resolution_evidence` and `resolution_notes` (`422 RESOLUTION_EVIDENCE_REQUIRED`).
- Non-bypassable `UQ-01` conflicts (`SRC-01` vs `SRC-02`) are blocked from `RESOLVED` (`409 NON_BYPASSABLE_CONFLICT`).
