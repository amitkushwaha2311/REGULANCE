# TURNOVER_CAPACITY_CONFLICT_ANALYSIS.md — REGULENS (Phase 2)

**Research Date:** 17 December 2026  
**Investigation:** Mandatory Workstream A2 — Resolving the 2026 Turnover Threshold vs. Schedule 1 Capacity (2 MT/day) Conflict.  
**Rule:** Do not force a legal conclusion where official texts appear inconsistent.

---

## 1. Source-by-Source Comparison

| Source | Date / Effective Date | Turnover Criteria | Capacity Criteria (General Food Processing) | Apparent Tension |
| :--- | :--- | :--- | :--- | :--- |
| **FSSAI Licensing & Registration Regs, 2011 — Version-III** (`SRC-01`) | Consolidated `2026-12-04` | Incorporates 2026 turnover bands | **Schedule 1** still lists **> 2 MT/day** installed capacity for general food-processing units under Central Licensing Authority | Retaining Schedule 1 > 2 MT/day means a unit with turnover ₹10 Cr (State band) but capacity 3 MT/day is pulled into Central License. |
| **Gazette Notification `RCD-01002/1/2021-Regulatory-FSSAI-Part(1)`** (`SRC-02`) | Published `2026-03-10`; Effective `2026-04-01` | Basic ≤ ₹1.5 Cr; State > ₹1.5 Cr–₹50 Cr; Central > ₹50 Cr | Focuses on restructuring turnover thresholds to ease compliance | Does not explicitly state that all Schedule 1 capacity caps are abolished. |
| **FoSCoS Eligibility Tables** (`SRC-03`) | Live Portal (2026) | Presents general manufacturing via revised turnover bands | Retains capacity-based KoB rules (≤ 100 kg/day Basic; 101 kg–2 MT State; > 2 MT Central) | Portal enforces **both** turnover and capacity checks simultaneously (strictest tier wins). |

---

## 2. Timeline of Amendments
1. **2011-08-01 (`SRC-01` Base):** Original 2011 Regulations established ₹12 lakh Basic Registration, Schedule 1 Central Licensing (> 2 MT/day general food processing, > 50,000 L/day dairy, etc.), and State License for intermediate tiers.
2. **2026-03-10 (`SRC-02`):** FSSAI notified `RCD-01002/1/2021-Regulatory-FSSAI-Part(1)` raising turnover bands (Basic ≤ ₹1.5 Cr, State ≤ ₹50 Cr, Central > ₹50 Cr) and introducing perpetual validity.
3. **2026-04-01 (`SRC-02` Effective):** Revised turnover bands took legal effect.
4. **2026-12-04 (`SRC-01` Version-III):** Consolidated regulations still retain Schedule 1 capacity thresholds (> 2 MT/day for general food processing).

---

## 3. Evidence-Supported Legal Interpretation & Unresolved Issues

### What Is Clear **[VERIFIED]**:
- The **> 2 MT/day** criterion in Schedule 1 applies to general food manufacturing/processing units (distinct from sector-specific dairy 50,000 L/day and vegetable oil 2 MT/day rules).
- FoSCoS implements eligibility as a **conjunctive/max-tier check**: exceeding *either* the turnover cap *or* the daily capacity cap moves the applicant up a tier.
- Schedule 1 was **not** repealed by `SRC-02`.

### What Remains Unresolved **[UNRESOLVED]**:
1. **Installed Capacity vs. Actual Daily Production:** Schedule 1 refers to **installed capacity** (> 2 MT/day), whereas micro/small manufacturers often run single-shift actual output (e.g., 800 kg/day) on machinery rated higher on paper (e.g., 2.5 MT/day 24-hour rating). No public 2026 FSSAI circular in our verified set clarifies whether FoSCoS/inspectors evaluate 8-hour shift capacity or 24-hour nameplate rating when turnover is ≤ ₹50 Cr.
2. **Low-Turnover / High-Capacity Edge Case:** If a packaged snacks unit has turnover of ₹1.2 Crore (under the new ₹1.5 Cr Basic band) but installed capacity of 2.5 MT/day, `SRC-01` Schedule 1 points to Central License while a turnover-only reading of `SRC-02` points to Basic Registration.

---

## 4. Safe REGULENS Handling Recommendation
1. **Default Deterministic Rule:** Apply **highest-tier-wins** (`max(turnover_tier, capacity_tier, special_category_tier)`), which aligns with `SRC-01` Schedule 1 and `SRC-03` FoSCoS validation.
2. **Conflict / Edge-Case Flagging:** Whenever `capacity_tier != turnover_tier` (especially when turnover ≤ ₹50 Cr AND installed capacity > 2 MT/day, or when installed nameplate capacity differs from actual daily output), REGULENS **must**:
   - Classify the conflict explicitly in the decision trace,
   - Cite both `SRC-01` (Schedule 1, Version-III `2026-12-04`) and `SRC-02` (`RCD-01002/1/2021`, `2026-04-01`), and
   - Mark the edge case **`UNRESOLVED — ESCALATE`** to the State/Central Licensing Authority or Food Safety Mitra for written confirmation before filing.
