# REGULENS — Phase 10.1 Conversation Reliability Report

**Date:** 2026-12-30  
**Branch:** `feature/frontend-task-9-gp-replication`

---

## 1. Reliability Enhancements & Verified Controls

1. **Multi-Turn Draft Deduplication ([routes.py](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/backend/app/api/v1/routes.py)):**
   - Updated `POST /api/v1/language/intake` and `POST /api/v1/businesses/{business_id}/facts` to deactivate older *unconfirmed* (`user_confirmed=False`, `is_active=True`) drafts for the same `(profile_id, fact_key)` when a newer draft is submitted.
   - Already-confirmed facts are **never** deactivated by unconfirmed drafts; they are only superseded when a new or corrected fact is explicitly confirmed.
2. **Idempotent Confirmation:**
   - `POST /api/v1/facts/{fact_id}/confirm` checks `if not fact.user_confirmed`, preventing duplicate `UserConfirmation` rows and duplicate `FACT_CONFIRMED` audit events on repeated confirmation calls.
3. **Correction & Provenance Preservation ([decision_pack_service.py](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/backend/app/services/decision_pack_service.py)):**
   - `POST /api/v1/facts/{fact_id}/correct` deactivates older active facts with the same `fact_key` and records `UserConfirmation(action="CORRECT", previous_value=..., confirmed_value=...)`.
   - `DecisionPack` provenance now includes `original_lang`, `raw_transcript`, `translated_en`, `confirmation_action`, `previous_value`, and `confirmed_at`.
4. **Ambiguous Input Safety:**
   - Ambiguous ranges (e.g., `"1500 or 2500 kg"`) extract zero candidate facts (`[]`) and trigger `NEEDS_CLARIFICATION` rather than guessing.
