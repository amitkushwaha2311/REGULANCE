# REGULENS — Phase 14 Business Scenario Evaluation

**Date:** 2026-12-30  
**Target Users:** Indian MSME packaged-snacks manufacturers (Cat 15.1 / 15.2) navigating FSSAI Registration (Form A) and State/Central Licensing (Form B).  
**Note:** All scenarios below use **clearly labelled synthetic test data** (`SYNTH-01` to `SYNTH-09`) in [test_phase14_evaluation_demo.py](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/tests/test_phase14_evaluation_demo.py). They do not represent real customers.

---

## 1. Synthetic Scenario Coverage & Outcomes

| Scenario ID | Synthetic Business Profile | Expected Pathway | Expected Status | Traceable Sources |
|---|---|---|---|---|
| `SYNTH-01` | Small snacks maker (₹40L, 60 kg/day) | `BASIC` | `APPLICABLE` | `SRC-02` |
| `SYNTH-02` | Growing manufacturer near threshold (₹1.55 Cr, 90 kg/day) | `STATE` | `APPLICABLE` | `SRC-02` |
| `SYNTH-03` | High-capacity manufacturer (₹55 Cr, 2500 kg/day) | `CENTRAL` | `APPLICABLE` | `SRC-02` |
| `SYNTH-04` | Import/export snacks business (₹50L, 50 kg/day, `import_export=True`) | `CENTRAL` | `APPLICABLE` | `SRC-01` |
| `SYNTH-05` | Multi-state operations (₹60L, 80 kg/day, `multi_state_operations=True`) | `CENTRAL` | `APPLICABLE` | `SRC-01` |
| `SYNTH-06` | Missing required capacity (`daily_capacity_kg=None`) | `NEEDS_CLARIFICATION` | `UNRESOLVED` | Clarification prompt |
| `SYNTH-07` | `UQ-01` conflict (₹1.2 Cr, 2500 kg/day > 2 MT/day) | `ESCALATE` | `UNRESOLVED` | `SRC-01`, `SRC-02` |
| `SYNTH-08` | Contradictory installed (2200 kg/day) vs actual (1500 kg/day) production | `ESCALATE` | `UNRESOLVED` | `SRC-01`, `SRC-02` |
| `SYNTH-09` | Future (`SRC-06`, 2027-07-01) & superseded (`SRC-01-LEGACY-12L`) isolation; pre-2026-04-01 eval | `ESCALATE` (pre-effective) | `UNRESOLVED` | `SRC-02` |

## 2. Demonstrated Business Value

- Eliminates silent guesswork when turnover or capacity facts are missing or contradictory.
- Separates Form A (Basic) vs Form B (State/Central) readiness from unverified document uploads.
- Produces an auditable, SHA-256-verified Decision Pack (JSON + Unicode PDF) with exact statutory citations.
