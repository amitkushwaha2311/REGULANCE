# REGULENS — Phase 14 Decision Accuracy & Safety Report

**Date:** 2026-12-30

## 1. Safety & Determinism Guarantees

- **Deterministic Python Engine Authority:** `evaluate_rules()` in [rule_engine.py](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/backend/app/engine/rule_engine.py) is the sole authority for FSSAI eligibility; LLMs are never used for eligibility decisions.
- **P1–P6 Precedence:** Missing confirmed facts (P1) -> Source integrity & effective-date gate (P2) -> Nutraceutical/NSF out-of-scope gate (P3) -> `UQ-01` conflict gate (P4) -> Special category overrides (P5) -> Standard max-tier (P6).
- **Non-Bypassable `UQ-01`:** Conflicting capacity (> 2 MT/day Central) vs turnover (<= ₹50 Cr Basic/State) always fails closed (`ESCALATE` / `UNRESOLVED`) and cannot be marked `RESOLVED` via `PATCH /api/v1/escalations/{id}` (`409 NON_BYPASSABLE_CONFLICT`).
- **Unconfirmed Fact Exclusion:** `run_evaluation()` and `build_structured_mock_application()` consume only `BusinessFact` rows where `is_active=True` and `user_confirmed=True`.
- **Source Traceability:** Every `APPLICABLE` and `ESCALATE` decision records `Evidence` rows linking `rule_id`, `source_id`, `source_version_id`, `provision_id`, `effective_date`, and `sha256_hash`.
