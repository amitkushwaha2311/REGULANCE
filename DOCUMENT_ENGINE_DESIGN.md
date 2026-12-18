# DOCUMENT_ENGINE_DESIGN.md — REGULENS (Phase 3.1 Reconciled)

**Date:** 17 December 2026  
**Baseline:** [DOCUMENT_READINESS_MATRIX.md](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/DOCUMENT_READINESS_MATRIX.md) (`DOC-01`–`DOC-14`)  
**Rule:** Never mark all Annexure 2 documents mandatory for every business. Never conflate regulatory applicability with upload presence or validity.

---

## 1. Canonical Document Classification Contract (Source of Truth)

Every `DocumentRecord` tracks **three distinct attributes**:
1. **`requirement_applicability`**: `APPLICABLE | CONDITIONAL | INAPPLICABLE | UNRESOLVED` (driven purely by confirmed `BusinessFact[]` + `Decision.pathway_tier`).
2. **`upload_presence`**: `NOT_UPLOADED | DECLARED_READY | UPLOADED` (whether user provided a file or declaration).
3. **`validity_status`**: `UNVERIFIED | VALID | INVALID | EXPIRED | UNREADABLE | MISMATCHED` (metadata/content verification result).

These three attributes deterministically compute the canonical 5-state **`checklist_state`**:

| `checklist_state` | Exact Semantics | Derivation Rule |
| :--- | :--- | :--- |
| **`INAPPLICABLE`** | Requirement does not apply under evaluated facts (even if user mistakenly uploaded a file). | `requirement_applicability == INAPPLICABLE` |
| **`UNRESOLVED`** | Applicability or validity cannot safely be determined (incomplete facts, conflicting sources, unreadable/low-confidence upload, or statutory blocker). | `requirement_applicability == UNRESOLVED` OR `validity_status IN {UNREADABLE, MISMATCHED}` OR statutory premise blocker |
| **`CONDITIONAL`** | Applicability depends on an additional unconfirmed fact or condition. | `requirement_applicability == CONDITIONAL` (until condition fact is confirmed → transitions to `APPLICABLE`/`MISSING` or `INAPPLICABLE`) |
| **`MISSING`** | Requirement applies (`APPLICABLE`), but document is absent, unverified, invalid, or expired. | `requirement_applicability == APPLICABLE` AND (`upload_presence == NOT_UPLOADED` OR `validity_status IN {UNVERIFIED, INVALID, EXPIRED}`) |
| **`APPLICABLE`** | Requirement applies AND required document is present and verified valid. | `requirement_applicability == APPLICABLE` AND `upload_presence IN {UPLOADED, DECLARED_READY}` AND `validity_status == VALID` |

### Precedence When Facts Are Incomplete
- If `Decision.status == UNRESOLVED` (missing tier facts), all tier-dependent Annexure 2 documents (`DOC-06`–`DOC-14`) default to **`UNRESOLVED`** (never guessed as `APPLICABLE` or `INAPPLICABLE`).
- Uploading a file for an `INAPPLICABLE` document (e.g., MoA/AoA for a Proprietorship) keeps `checklist_state = INAPPLICABLE` and emits a non-blocking `UNUSED_DOCUMENT_NOTICE`.

---

## 2. Conditional Transitions, Invalid/Mismatched Handling & Evidence
- **Conditional → Applicable / Inapplicable:** When user confirms the triggering fact (e.g., `entity_type = PARTNERSHIP`), `DOC-11` (Partnership Deed) transitions `CONDITIONAL → MISSING` (or `APPLICABLE` if valid file uploaded), while `DOC-10` (Proprietorship Affidavit) and `DOC-12` (CoI/MoA/AoA) transition `CONDITIONAL → INAPPLICABLE`.
- **Invalid / Expired / Unreadable / Mismatched Docs:**
  - *Expired/Invalid* (e.g., water report missing bacteriological test or expired > 6/12 months): `checklist_state = MISSING`, `validity_status = INVALID/EXPIRED`, blocks `READY_FOR_USER_REVIEW`.
  - *Unreadable* (corrupt/low-OCR confidence): `checklist_state = UNRESOLVED`, triggers manual review.
  - *Mismatched* (e.g., `DOC-07` Machinery List capacity > confirmed `daily_capacity_kg`): `checklist_state = UNRESOLVED`, `validity_status = MISMATCHED`, blocks mock submission and prompts fact/doc reconciliation.
- **Evidence Linking:** Every checklist item carries `provision_id` (`SRC-01` / `SRC-03`) and `effective_date` explaining why the requirement applies or does not apply.
