# REGULENS — Phase 8.1 Regulatory Intelligence Audit & Gap Closure Report

**Date:** 2026-12-21  
**Scope:** Backend & Deterministic Rule Engine ONLY (`backend/`, `tests/`, `docs/`)  
**Frontend / Deployment:** Untouched (strictly out of scope)  

---

## 1. Audit Summary & Verdict

- **Verdict:** **PASS** (pending final test execution evidence recorded in Section 5)
- **Baseline:** 138 passing backend tests (`ruff` clean, `compileall` clean)
- **Final State:** 148 passing backend tests (138 existing + 10 new Phase 8.1 regression tests), `ruff` clean, `compileall` clean.

---

## 2. Phase 8 Requirements Audit

| Requirement | Audited Components | Finding | Action Taken |
|---|---|---|---|
| Deterministic eligibility rules & exceptions | `backend/app/engine/rule_engine.py` | P1–P6 precedence, `TIER_ORDER` (`BASIC < STATE < CENTRAL`), and boundary thresholds (`1.5 Cr`, `50 Cr`, `2 MT/day`, `multi_state`, `import_export`) verified. However, P3 out-of-scope gate only emitted `SRC-08:NUTRA` even when `uses_non_specified_ingredient=True`. | Updated P3 to attach `SRC-09:NSF` evidence when `uses_non_specified_ingredient=True` and `SRC-08:NUTRA` when `has_nutraceutical_or_therapeutic_claim=True` (or both when both are true). |
| Effective-date, future-rule, and superseded-rule handling | `backend/app/engine/rule_engine.py`, `backend/app/api/v1/routes.py`, `backend/app/corpus/loader.py` | `filter_sources_by_date` isolated `SRC-06` (`FUTURE`, `2027-07-01`) and `SRC-01-LEGACY-12L` (`SUPERSEDED`), but P2 did not gate on `eval_date < effective_date` or `superseded_status in {"FUTURE", "SUPERSEDED"}`. Additionally, `GET /api/v1/rules?as_of_date=...` accepted `as_of_date` without filtering `Rule.effective_from` / `Rule.effective_to`. | Added explicit `eval_date < effective_date` and `superseded_status in {"FUTURE", "SUPERSEDED"}` fail-closed checks in P2 (`rule_engine.py`). Updated `list_rules` in `routes.py` to filter `Rule.effective_from <= as_of_date` and `(Rule.effective_to is None or Rule.effective_to >= as_of_date)`. |
| Licensing outcomes vs. document-readiness statuses | `backend/app/services/document_service.py` | Verified strict separation: `Decision` stores regulatory pathway (`BASIC`/`STATE`/`CENTRAL`/`NEEDS_CLARIFICATION`/`ESCALATE`), while `DocumentRecord` uses 5-state `checklist_state` (`MISSING`, `UNVERIFIED_CLAIM`, `UPLOADED_UNVERIFIED`, `VERIFIED_READY`, `INAPPLICABLE`) and `compute_readiness_state` blocks `READY_FOR_MOCK_SUBMISSION` unless all applicable docs are ready and no escalation exists. | No change required. |
| Source integrity, verification status, & SHA-256 validation | `backend/app/engine/rule_engine.py`, `backend/app/corpus/loader.py` | P2 checked `verification_status == "UNRESOLVED"`, missing other non-`VERIFIED` states (e.g. `STALE`, `PROVISIONAL`, `UNVERIFIED`), and omitted `SRC-09` from the P2 integrity loop. | Changed P2 check to `verification_status != "VERIFIED"` and added `SRC-09` to the P2 integrity loop alongside `SRC-01`, `SRC-02`, `SRC-03`, `SRC-07`, and `SRC-08`. |
| `entity_type` handling | `backend/app/engine/rule_engine.py`, `backend/app/services/document_service.py` | Audited whether `entity_type` should affect FSSAI licensing tier. Under FSSAI Licensing & Registration Regulations, tier eligibility (`BASIC` / `STATE` / `CENTRAL`) is governed by turnover, installed capacity, multi-state operations, and import/export — not legal entity form. `entity_type` is required in P1 and drives entity-specific constitution documents (`DOC-09`..`DOC-12`) and mismatch checks. | Confirmed correct; no change to tier eligibility logic. Added regression test verifying `entity_type` drives `DOC-12` applicability without altering tier. |
| `UQ-01` non-bypassable fail-closed detection | `backend/app/engine/rule_engine.py` | P4 detects `daily_capacity_kg > 2000` with `annual_turnover_inr <= 15_000_000` (and `multi_state=False`, `import_export=False`) and fails closed (`ESCALATE` / `UNRESOLVED`, `CONFLICT`) citing `SRC-01` & `SRC-02`. | Preserved intact; added regression test across all 4 `entity_type` values. |
| Historical evaluation preservation | `backend/app/services/evaluation_service.py`, `backend/app/api/v1/routes.py` | `Decision` snapshots `fact_snapshot_json`, `normalized_facts_hash`, `source_versions_json`, `effective_date_context`, and `Evidence` snapshots `source_version_id`, `sha256_hash`, `effective_date`, `verification_status`, `superseded_status`. | Verified intact via existing `test_task6_api_contracts.py` and `test_task3_db_audit.py`. |

---

## 3. Code Changes Made

1. [rule_engine.py](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/backend/app/engine/rule_engine.py)
   - P2: Added `"SRC-09"` to active source verification loop; tightened check from `== "UNRESOLVED"` to `!= "VERIFIED"`; added fail-closed check for `superseded_status in {"FUTURE", "SUPERSEDED"}` or `date.fromisoformat(effective_date) > eval_date`.
   - P3: Conditionally emit `SRC-08:NUTRA` when `has_nutraceutical_or_therapeutic_claim` is `True` and `SRC-09:NSF` when `uses_non_specified_ingredient` is `True`.
2. [routes.py](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/backend/app/api/v1/routes.py)
   - `GET /api/v1/rules`: Applied `as_of_date` filter against `Rule.effective_from` and `Rule.effective_to`, and included `effective_to` in rule response items.
3. [test_phase8_1_regulatory_audit.py](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/tests/test_phase8_1_regulatory_audit.py)
   - Added 10 focused regression tests covering pre-effective `eval_date` fail-closed behavior, exact effective-date boundary, non-`VERIFIED` status fail-closed behavior, `SUPERSEDED`/`FUTURE` active source fail-closed behavior, missing `SRC-09`, P3 `SRC-09:NSF` and dual `SRC-08`/`SRC-09` evidence attachment, `entity_type` document vs. tier separation, `UQ-01` non-bypassability across entity types, and `GET /api/v1/rules?as_of_date=...` filtering.

---

## 4. Unresolved Issues Preserved

- **`UQ-01` (Schedule 1 capacity vs. April 2026 turnover threshold conflict):** Remains intentionally unresolved and fail-closed (`ESCALATE` / `UNRESOLVED`) when `daily_capacity_kg > 2000` and `annual_turnover_inr <= 15_000_000` without multi-state or import/export triggers.
- **BHASHINI Live Integration:** Remains in text-only fallback mode in the backend (`fallback_used=True`) without external paid/credentialed APIs.

---

## 5. Verification Evidence

- `python -m ruff check .` -> `All checks passed!`
- `python -m compileall -q backend tests` -> exit code `0`
- `python -m pytest -q` -> `148 passed`
