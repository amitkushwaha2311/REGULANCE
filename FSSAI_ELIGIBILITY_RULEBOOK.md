# FSSAI_ELIGIBILITY_RULEBOOK.md — REGULENS (Phase 2)

**Research Date:** 2026-12-17  
**Domain:** FSSAI Registration & Licensing (Packaged Snacks Manufacturing, India)  
**Primary Sources:** `SRC-01`, `SRC-02`, `SRC-03` (see [REGULATORY_SOURCE_REGISTER.md](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/REGULATORY_SOURCE_REGISTER.md))

---

## 1. Core Eligibility Tiers (Effective 1 April 2026)

| Tier | Form | Annual Turnover Band **[VERIFIED — SRC-02]** | General Food Mfg. Capacity **[VERIFIED — SRC-01 / SRC-03]** | Standard Fee **[PROVISIONAL — SRC-03]** |
| :--- | :--- | :--- | :--- | :--- |
| **Basic Registration** | Form A | Up to **₹1.5 Crore** | Up to **100 kg/ltr per day** | ₹100 / year |
| **State License** | Form B | Above **₹1.5 Crore** up to **₹50 Crore** | **101 kg/ltr to 2 MT per day** | ₹2,000 – ₹5,000 / year (varies by scale/KoB) |
| **Central License** | Form B | Above **₹50 Crore** | **Above 2 MT per day** *(see Conflict Analysis in `TURNOVER_CAPACITY_CONFLICT_ANALYSIS.md`)* | ₹7,500 / year |

> **Critical Rule:** Eligibility follows the **highest applicable tier** across turnover, production capacity, and special-category overrides (import, export, multi-state, nutraceutical, etc.). Turnover alone never determines the tier.

---

## 2. Deterministic Eligibility Rules (Packaged Snacks Manufacturing)

| Rule ID | Condition | Resulting Tier / Status | Citation & Effective Date | Verification |
| :--- | :--- | :--- | :--- | :--- |
| **ELIG-01** | Activity = Manufacturing/Processing AND Special Category Override = True (Importer / 100% EOU / Multi-State Head Office / Nutraceutical / NSF / Central Govt Premises) | **CENTRAL LICENSE (Form B)** | `SRC-01` (Schedule 1), `SRC-03`, `SRC-08`, `SRC-09` | **VERIFIED** |
| **ELIG-02** | Annual Turnover > ₹50 Crore | **CENTRAL LICENSE (Form B)** | `SRC-02` (effective `2026-04-01`) | **VERIFIED** |
| **ELIG-03** | Installed/Daily Production Capacity > 2 MT/day (2,000 kg/day) | **CENTRAL LICENSE (Form B)** *(Subject to `TURNOVER_CAPACITY_CONFLICT_ANALYSIS.md` escalation check if turnover ≤ ₹50 Cr)* | `SRC-01` (Schedule 1), `SRC-03` | **PROVISIONAL / CONFLICT-FLAGGED** |
| **ELIG-04** | Annual Turnover > ₹1.5 Crore AND ≤ ₹50 Crore (and no Central override) | **STATE LICENSE (Form B)** | `SRC-02` (effective `2026-04-01`) | **VERIFIED** |
| **ELIG-05** | Production Capacity > 100 kg/day AND ≤ 2 MT/day (even if Turnover ≤ ₹1.5 Crore, no Central override) | **STATE LICENSE (Form B)** | `SRC-01`, `SRC-03` | **VERIFIED** |
| **ELIG-06** | Annual Turnover ≤ ₹1.5 Crore AND Production Capacity ≤ 100 kg/day AND Single-State AND No Central Override | **BASIC REGISTRATION (Form A)** | `SRC-02` (`2026-04-01`), `SRC-03` | **VERIFIED** |
| **ELIG-07** | Any required eligibility fact (turnover, kg/day capacity, state count, import/export, product type) is `MISSING` | **UNRESOLVED (Clarify)** — Do not assume | Safety Boundary (`REQUIREMENTS.md`) | **VERIFIED** |

---

## 3. Lifecycle Compliance Rules (Post-Grant Obligations)

### 3.1 Validity & Renewal (`SRC-01`, `SRC-02`)
- **Perpetual Validity [VERIFIED — SRC-02]:** Under the 2026 amendments, registrations and licenses move to **perpetual validity** subject to periodic fee submissions and risk-based inspections, removing routine expiration roadblocks.
- **Renewal / Fee Continuity [PROVISIONAL]:** Exact periodic fee intervals and late-fee penalties under Version-III must be confirmed in the full Gazette text before automated fee-calendar calculation.

### 3.2 Annual Returns (`SRC-01` — Reg 2.1.13)
- **Form D-1 [VERIFIED]:** Every licensed manufacturer/processor/re-packer/re-labeller/importer holding a State or Central License **must** file **Form D-1** electronically on FoSCoS on or before **31st May** every year for the preceding financial year.
- **Basic Registration Exemption [PROVISIONAL]:** Petty food manufacturers under Basic Registration (Form A) are historically exempt from Form D-1; verify against Version-III text in Phase 3.

### 3.3 Modification, Transfer, Suspension & Inspection (`SRC-01`, `SRC-03`)
- **Modification:** Any change in address, installed capacity, product category (KoB), or turnover crossing tier boundaries requires a **Modification Application** on FoSCoS before operating at the new scale.
- **Suspension / Cancellation:** Non-compliance with Schedule 4 hygiene, false declarations, or failure to rectify improvement notices can trigger suspension/cancellation by the Designated Officer.
- **Inspection:** Risk-based inspections apply; Form B manufacturers must maintain Schedule 4 records, water test reports, and FSMS plans on-site.
