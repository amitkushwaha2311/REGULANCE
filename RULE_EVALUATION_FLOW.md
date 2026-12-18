# RULE_EVALUATION_FLOW.md — REGULENS (Phase 3.1 Reconciled)

**Date:** 17 December 2026  
**Purpose:** Visual evaluation order matching P1–P6 in [REGULATORY_RULE_ENGINE_DESIGN.md](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/REGULATORY_RULE_ENGINE_DESIGN.md).

```mermaid
flowchart TD
    START(["Confirmed BusinessFacts + RuleVersion + EvalDate"]) --> P1{"P1: All Required Facts\nPresent & Confirmed?"}
    P1 -- "No" --> CLARIFY["Return UNRESOLVED\nNEEDS_CLARIFICATION"]
    P1 -- "Yes" --> P2{"P2: Active Sources Valid?\n(Exclude FUTURE 2027-07-01 & SUPERSEDED 12L)"}
    P2 -- "Hash Err / Stale" --> ESC_STALE["Return UNRESOLVED\nESCALATE (Source Integrity)"]
    P2 -- "Valid" --> P3{"P3: Nutraceutical / NSF /\nTherapeutic Claims?"}
    P3 -- "Yes" --> ESC_OOS["Return UNRESOLVED\nESCALATE (OUT_OF_SCOPE)"]
    P3 -- "No" --> P4{"P4: UQ-01 Conflict?\n(>2 MT/day & Turnover <=50Cr OR\nInstalled vs Actual Crosses 2 MT)"}
    P4 -- "Yes (Cannot Bypass)" --> ESC_CONF["Return UNRESOLVED\nPreserve Both Sources -> ESCALATE"]
    P4 -- "No" --> P5{"P5: Importer / 100% EOU /\nMulti-State HO?"}
    P5 -- "Yes" --> CENTRAL["Return APPLICABLE: CENTRAL\nLink Evidence (ELIG-01)"]
    P5 -- "No" --> P6["P6: max_tier(Turnover_Tier, Capacity_Tier)\nBASIC(1) < STATE(2) < CENTRAL(3)"]
    P6 --> DOC["Document Readiness Engine\n(5-State Classification)"]
    DOC --> DONE(["Return Decision + Evidence + AuditEvent"])
```
