# PHASE_5_RULE_ENGINE_VALIDATION.md — REGULENS (Phase 5)

**Date:** 17 December 2026  
**Module:** `backend/app/engine/rule_engine.py`

## 1. Core Rule-Engine Checks
- **P1–P6 Precedence & `TIER_ORDER` (`BASIC < STATE < CENTRAL`):** Verified (`T-01`–`T-10`).
- **Superseded ₹12L Cap:** Marked `SUPERSEDED`, excluded from active evaluation (`test_t09`, `test_effective_date_isolates_2027_and_retires_12l`).
- **Future `2027-07-01` Rule (`SRC-06`):** Isolated from `2026-12-17` evaluation; surfaced only as advisory (`test_t09`).
- **Unconfirmed Facts:** Ignored by `evaluation_service.py`; triggers `NEEDS_CLARIFICATION` (`test_api_business_fact_confirm_and_evaluation_reproducibility`).

## 2. UQ-01 Adversarial Test Results
All bypass vectors tested in `test_task4_rule_engine.py` and `test_phase5_validation.py`:
1. **Special-category shortcuts (`import_export`, `is_100_pct_eou`, `multi_state_operations`)** + `> 2 MT/day` & `≤ ₹50 Cr` → **Blocked at P4**, returns `UNRESOLVED / ESCALATE (CONFLICT)` (`test_uq01_cannot_be_bypassed_by_special_category_importer_or_eou`).
2. **Repeated API evaluations** → Consistently `UNRESOLVED / ESCALATE` (`test_uq01_cannot_be_bypassed_by_repeated_evaluations_or_api`).
3. **Stale/unverified source + conflict** → Fails closed at P2 (`UNRESOLVED / ESCALATE`) (`test_uq01_stale_source_and_future_rule_with_conflict`).
4. **Installed vs. actual production crossing 2 MT/day** → `UNRESOLVED / ESCALATE` (`test_t08`).
- **Status:** **PASS**
