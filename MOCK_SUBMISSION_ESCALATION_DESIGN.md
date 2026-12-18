# MOCK_SUBMISSION_ESCALATION_DESIGN.md — REGULENS (Phase 3.1 Reconciled)

**Date:** 17 December 2026  
**Strict Boundary:** No real FoSCoS login, no automated portal submission, no claim of official approval.

---

## 1. Application-Readiness States
Every session's preparation output maps deterministically from `Decision.status` and the 5-state `DocumentRecord.checklist_state` ([DOCUMENT_ENGINE_DESIGN.md](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/DOCUMENT_ENGINE_DESIGN.md)):

1. **`READY_FOR_USER_REVIEW`**: `Decision.status == APPLICABLE` AND zero documents have `checklist_state IN {MISSING, UNRESOLVED}` (all required docs are `APPLICABLE` + `VALID`). Generates **Mock Form A** or **Mock Form B** JSON with mandatory banner: *"NON-OFFICIAL DRAFT PREPARATION PACKAGE — NOT SUBMITTED TO FoSCoS OR APPROVED BY FSSAI."*
2. **`INCOMPLETE`**: `Decision.status == APPLICABLE`, but ≥ 1 required document has `checklist_state == MISSING` (absent, invalid, expired, or unverified). Mock submission is **locked**.
3. **`UNRESOLVED`**: `Decision.pathway_tier == NEEDS_CLARIFICATION`, OR `Decision.status == UNRESOLVED` (e.g., `UQ-01` conflict), OR ≥ 1 document has `checklist_state == UNRESOLVED` (e.g., `MISMATCHED` / `UNREADABLE`).
4. **`REQUIRES_HUMAN_ASSISTANCE`**: `Escalation` triggered (`CONFLICT`, `NON_COMPLIANT`, `OUT_OF_SCOPE`, or `LOW_CONFIDENCE`).

---

## 2. Draft Outputs Prepared
- **Mock Form A / Form B Payload:** Mapped JSON (`FORM_A_FORM_B_FIELD_MAPPING.md`).
- **Application-Readiness Report:** Confirmed facts, pathway, citations, and 5-state document checklist.
- **Draft Clarification / Escalation Brief:** Confirmed facts, conflicting `Evidence[]`, exact legal questions, and recommended authority (**State Food Safety Officer**, **FSSAI Central Licensing Authority**, **FSSAI Helpdesk**, or **Food Safety Mitra**).
