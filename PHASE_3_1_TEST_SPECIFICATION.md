# PHASE_3_1_TEST_SPECIFICATION.md — REGULENS (Phase 3.1)

**Date:** 17 December 2026  
**Scope:** Rule-Engine Boundary/Negative Tests & Full 5-Demo-Scenario Validation (Specification only — no Python test code written).

---

## 1. Deterministic Rule-Engine Unit, Boundary & Negative Tests

| Test ID | Test Case | Input Facts / Context | Expected Output (`status / pathway`) |
| :--- | :--- | :--- | :--- |
| **T-01** | Missing turnover | `annual_turnover_inr = None`, `daily_capacity_kg = 80` | `UNRESOLVED / NEEDS_CLARIFICATION` (`missing_fact_key=annual_turnover_inr`) |
| **T-02** | Missing capacity | `annual_turnover_inr = 22_000_000`, `daily_capacity_kg = None` | `UNRESOLVED / NEEDS_CLARIFICATION` (`missing_fact_key=daily_capacity_kg`) |
| **T-03** | Exactly 2 MT/day | `annual_turnover_inr = 100_000_000` (₹10 Cr), `installed_capacity_kg_day = 2000` | `APPLICABLE / STATE` (2,000 kg/day is upper bound of State License) |
| **T-04** | Above 2 MT/day + Low Turnover (`UQ-01`) | `annual_turnover_inr = 12_000_000` (₹1.2 Cr), `installed_capacity_kg_day = 2500` | `UNRESOLVED / ESCALATE` (`CONFLICT` citing `SRC-01` Sch 1 + `SRC-02`) |
| **T-05** | Below 2 MT/day + Low Turnover | `annual_turnover_inr = 4_000_000` (₹40L), `installed_capacity_kg_day = 1500` | `APPLICABLE / STATE` (`c_tier = STATE > t_tier = BASIC`) |
| **T-06** | Turnover boundaries | ₹1.5 Cr (`15_000_000`) vs ₹1.500001 Cr vs ₹50 Cr (`500_000_000`) vs > ₹50 Cr | `BASIC` (≤100kg) / `STATE` / `STATE` / `CENTRAL` |
| **T-07** | Special-category overrides | `is_importer = True` (₹40L, 60kg) vs `marketplace_seller = True` (₹40L, 60kg) | Importer → `CENTRAL`; Marketplace seller → `BASIC` (`SRC-07`) |
| **T-08** | Conflicting rules (`installed != actual`) | `installed = 2500 kg/day`, `actual = 500 kg/day`, turnover ₹5 Cr | `UNRESOLVED / ESCALATE` (`UQ-01` conflict cannot be bypassed) |
| **T-09** | Future-effective rule (`2027-07-01`) | `eval_date = 2026-12-17` with `SRC-06` in repo | `SRC-06` excluded from active rules; shown only as 2027 advisory |
| **T-10** | Superseded & stale source | `eval_date = 2026-12-17` (₹12L retired) OR `verification_status = UNRESOLVED` | ₹12L never applied; stale/hash-mismatched source → `UNRESOLVED / ESCALATE` |

---

## 2. Validated 5 Demo Scenarios (End-to-End Contract Alignment)

| Scenario | Initial Facts | User Input | Extracted & Confirmed Facts | Rule Evaluation | Document Classification | Evidence Returned | Readiness State | Escalation | Acceptance Criteria |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Changed Fact Shifts Pathway** | Pune Proprietorship, ₹40L, 60 kg/day | Hinglish voice: capacity → 250 kg/day; then adding Dubai seasoning import | `turnover=40L`, `cap=250` → `is_importer=true` (all `confirmed=true`) | `BASIC` → `STATE` → `CENTRAL` (`ELIG-05` → `ELIG-01`) | `DOC-06/07/08` shift `INAPPLICABLE` → `MISSING`/`APPLICABLE`; `DOC-13` (IEC) → `MISSING` | `SRC-02` (`2026-04-01`), `SRC-03` (>100kg), `SRC-01` Sch 1 | `INCOMPLETE` until Form B/IEC docs ready, then `READY_FOR_USER_REVIEW` | None | `AC-1`, `AC-2`, `AC-5` |
| **2. Missing Info & Docs** | Indore, ₹2.2 Cr, Aadhaar + electricity bill | Hindi voice omitting capacity, entity type, state count | Confirms `PARTNERSHIP`, `400 kg/day`, `MP-only` | `NEEDS_CLARIFICATION` → `APPLICABLE / STATE` | `DOC-02/03`: `APPLICABLE`; `DOC-06/07/08/09/11`: `MISSING`; `DOC-12`: `INAPPLICABLE` | `SRC-02`, `SRC-03` Form B checklist | `INCOMPLETE` (mock locked) | None | `AC-4`, `AC-5` |
| **3. Ambiguous / Conflicting Rules** | Mysuru, ₹22L, 45 kg/day, Amazon seller | Code-mixed query on ₹12L vs ₹1.5 Cr & Amazon Central License | Confirms ₹22L, 45 kg/day, third-party marketplace seller | Turnover resolved (`SRC-02` vs `SUPERSEDED` ₹12L); Amazon KoB/edge check flagged | `UNRESOLVED` if KoB/edge ambiguous | `SRC-02` (`2026-04-01`), `SRC-01` (retired ₹12L), `SRC-07` | `UNRESOLVED` / `REQUIRES_HUMAN_ASSISTANCE` | `CONFLICT` brief to FSSAI Helpdesk | `AC-2`, `AC-6` |
| **4. Unmet Requirement** | Surat Proprietorship, ₹2.5 Cr, 500 kg/day | Hinglish voice: residential flat, untreated borewell water, no water report | All facts confirmed | `APPLICABLE / STATE` (tier), but statutory prerequisites fail | `DOC-08` (Water Report): `MISSING`; `DOC-03` (Residential premises): `UNRESOLVED` | `SRC-03` Form B, `SRC-01` Sch 4 | `REQUIRES_HUMAN_ASSISTANCE` (mock blocked) | `NON_COMPLIANT` guidance + FSO option | `AC-6` |
| **5. Mandatory Escalation** | Noida Pvt Ltd, ashwagandha snacks | English voice: "boosts immunity & controls blood sugar", 4 states, export | `nutraceutical/health_claim=true`, `multi_state=true`, `export=true` | P3 Gate → `UNRESOLVED / ESCALATE` (`OUT_OF_SCOPE`) | Tier-dependent Annexure 2 docs set to `UNRESOLVED` | `SRC-08` (2016), `SRC-09` (2017), `SRC-01` Sch 1 | `REQUIRES_HUMAN_ASSISTANCE` | `OUT_OF_SCOPE` brief to FSSAI CLA / Specialist | `AC-6` |
