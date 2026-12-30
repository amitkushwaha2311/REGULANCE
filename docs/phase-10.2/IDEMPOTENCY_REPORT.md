# REGULENS — Phase 10.2 Idempotency Report

**Date:** 2026-12-30  
**Branch:** `feature/frontend-task-9-gp-replication`

---

## 1. Verified Idempotency & Duplicate Prevention

- **Fact Confirmation (`POST /api/v1/facts/{fact_id}/confirm`):** Idempotent when repeated on an already-confirmed fact (no duplicate `UserConfirmation` or `FACT_CONFIRMED` audit rows). Rejects superseded inactive drafts (`is_active=False, user_confirmed=False`) with `409 CONFLICT` so out-of-order retries cannot overwrite confirmed facts.
- **Draft Creation (`POST /api/v1/businesses/{id}/facts`, `POST /api/v1/language/intake`):** Deactivates older unconfirmed drafts for the same `(profile_id, fact_key)` without touching confirmed facts.
- **Decision Pack Generation (`POST /api/v1/decision-packs`):** Returns the existing `DecisionPack` when an identical `(profile_id, decision_id, pack_sha256)` pack already exists, preventing duplicate identical pack records on retries.

## 2. Untested Production Assumptions

- Distributed idempotency keys across multiple independent backend replicas are not implemented (single-DB uniqueness and hash checks are used).
