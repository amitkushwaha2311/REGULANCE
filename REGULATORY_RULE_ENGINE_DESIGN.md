# REGULATORY_RULE_ENGINE_DESIGN.md — REGULENS (Phase 3.1 Reconciled)

**Date:** 17 December 2026  
**Core Principle:** 100% deterministic Python evaluation over confirmed `BusinessFact` records. LLMs NEVER make final eligibility decisions.

---

## 1. Explicit Tier Ordering & Rule Precedence Table

**Canonical Tier Ordering:** `TIER_ORDER = {"BASIC": 1, "STATE": 2, "CENTRAL": 3}`  
`max_tier(a, b)` returns the tier with the higher `TIER_ORDER` integer value.

| Precedence | Gate / Rule Group | Fail-Closed Behaviour |
| :--- | :--- | :--- |
| **P1** | **Missing or Unconfirmed Required Facts** | Return `UNRESOLVED / NEEDS_CLARIFICATION` with `Clarification[]`. Never assume missing facts as `false`. |
| **P2** | **Source Integrity, Staleness & Effective-Date Filter** | Exclude `FUTURE` (`2027-07-01` `SRC-06`) and `SUPERSEDED` (pre-`2026-04-01` ₹12L). If any required `RegulatorySource` has `verification_status == UNRESOLVED` or hash mismatch → `UNRESOLVED / ESCALATE`. |
| **P3** | **Out-of-Scope / Specialized Category Gate** | Nutraceuticals (`SRC-08`), Non-Specified Foods (`SRC-09`), or therapeutic claims → `UNRESOLVED / ESCALATE (OUT_OF_SCOPE)`. |
| **P4** | **UQ-01 Capacity vs. Turnover Conflict Gate (Cannot Be Bypassed)** | Evaluate `t_tier` (`SRC-02`) and `c_tier` (`SRC-01`/`SRC-03`). If `(installed_capacity_kg_day > 2000 AND annual_turnover_inr <= 50_00_00_000)` OR `(installed_capacity_kg_day != actual_production_kg_day AND crosses_2000_kg_boundary)` → **MUST NOT** select a pathway by guessing; preserve both `Evidence` records, return `UNRESOLVED / ESCALATE (CONFLICT)`, and snapshot state. |
| **P5** | **Special Category Mandatory Central Overrides** | Importer, 100% EOU, Multi-State Head Office (`SRC-01` Sch 1) → `APPLICABLE / CENTRAL` (only if P4 conflict is absent; if P4 conflict exists, P4 wins). *(Note: Third-party marketplace sellers are NOT classified as e-commerce FBOs per `SRC-07`).* |
| **P6** | **Standard Turnover & Capacity Max-Tier** | `final_tier = max_tier(t_tier, c_tier)` → `APPLICABLE / (BASIC|STATE|CENTRAL)` with full `Evidence[]`. |

---

## 2. Deterministic Pseudocode (UQ-01 Safe)

```text
TIER_ORDER = {"BASIC": 1, "STATE": 2, "CENTRAL": 3}

FUNCTION evaluate_business(profile, confirmed_facts, rule_version, eval_date):
    # P1: Missing or unconfirmed facts -> Fail closed
    missing = check_required_facts(confirmed_facts, REQUIRED_KEYS)
    IF missing IS NOT EMPTY:
        RETURN Decision(status=UNRESOLVED, pathway=NEEDS_CLARIFICATION, clarifications=build_questions(missing))

    # P2: Filter active rules & verify source hashes/staleness
    active_rules, source_err = load_verified_active_rules(rule_version, eval_date)
    IF source_err:
        RETURN Decision(status=UNRESOLVED, pathway=ESCALATE, escalation=Escalation(CONFLICT_OR_STALE, source_err))

    # P3: Out-of-scope / Specialized categories
    IF facts.has_nutraceutical_or_therapeutic_claim OR facts.uses_non_specified_ingredient:
        RETURN Decision(status=UNRESOLVED, pathway=ESCALATE, escalation=Escalation(OUT_OF_SCOPE, ...))

    # P4: UQ-01 Conflict Check (Evaluated BEFORE P5/P6 so shortcuts cannot bypass it)
    t_tier = eval_turnover_tier(facts.annual_turnover_inr)       # <=1.5Cr: BASIC, <=50Cr: STATE, >50Cr: CENTRAL
    c_tier = eval_capacity_tier(facts.installed_capacity_kg_day) # <=100: BASIC, <=2000: STATE, >2000: CENTRAL
    IF (facts.installed_capacity_kg_day > 2000 AND facts.annual_turnover_inr <= 500_000_000)
       OR crosses_2mt_actual_vs_installed(facts):
        RETURN Decision(
            status=UNRESOLVED,
            pathway=ESCALATE,
            evidence=[evidence(SRC-01_SCH1, conflict=True), evidence(SRC-02_TURNOVER, conflict=True)],
            escalation=Escalation(CONFLICT, "UQ-01: Schedule 1 >2 MT/day vs 2026 turnover band")
        )

    # P5: Special category overrides
    IF facts.is_importer OR facts.is_100_pct_eou OR facts.multi_state_operations:
        RETURN Decision(status=APPLICABLE, pathway=CENTRAL, evidence=link_evidence(ELIG-01))

    # P6: Standard max_tier
    final_tier = BASIC if max(TIER_ORDER[t_tier], TIER_ORDER[c_tier]) == 1 else (STATE if 2 else CENTRAL)
    RETURN Decision(status=APPLICABLE, pathway=final_tier, evidence=link_evidence(t_tier, c_tier))
```
