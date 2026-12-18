# USER_JOURNEY.md — REGULENS (Phase 1)

**Research Date:** 2026-12-17  
**Journey:** FSSAI Registration / Licensing for Packaged Snacks Manufacturing (India)

---

## 1. End-to-End User Journey

```
[1. Voice/Text Onboarding]
        │
        ▼
[2. Transcription & Read-Back] ──(User corrects if needed)
        │
        ▼
[3. Structured Fact Extraction]
        │
        ├──► Missing / Ambiguous Facts? ──YES──► [Targeted Clarification Loop]
        │                                                 │
        ◄─────────────────────────────────────────────────┘
        │ NO
        ▼
[4. Explicit Fact Confirmation] ──(User confirms "Yes, this is accurate")
        │
        ▼
[5. Deterministic Rule Engine + Dated Source Retrieval]
        │
        ├──► Conflict / Out-of-Scope / Non-Compliant? ──YES──► [Human/Authority Escalation Brief]
        │
        │ NO (Clear Pathway)
        ▼
[6. Tailored Document Readiness Checklist]
    (Applicable | Conditional | Inapplicable | Missing)
        │
        ├──► Missing / Invalid Docs? ──YES──► [Readiness Gap Guidance + Re-check]
        │
        │ NO (Ready)
        ▼
[7. Mock Submission Package (Non-Official Draft)] + [Audit Log]
```

---

## 2. Regulatory Pathway & Required Business Facts (FSSAI)

### 2.1 Why Turnover Alone Is Insufficient
Under FSSAI regulations and the FoSCoS framework **[VERIFIED — FSSAI / FoSCoS, researched 2026-12-17]**, determining whether a packaged snacks manufacturer needs **Basic Registration (Form A)**, **State License (Form B)**, or **Central License (Form B)** depends on **multiple interacting facts**, not annual turnover alone:

| Business Fact | Why It Matters (Verified Rule Impact) |
| :--- | :--- |
| **1. Business Activity (Kind of Business)** | Manufacturing/processing triggers stricter technical document requirements (blueprint, machinery list, water report) than pure trading/retailing **[VERIFIED — FSSAI/FoSCoS]**. |
| **2. Product Category** | General packaged snacks (namkeen, chips, extruded snacks) follow general food manufacturing thresholds; dairy-based, edible-oil processing, or proprietary/novel/nutraceutical snacks have distinct capacity or Central License rules **[VERIFIED — FSSAI/FoSCoS]**. |
| **3. Annual Turnover** | Effective **April 1, 2026** (Gazette Notification `RCD-01002/1/2021-Regulatory-FSSAI-Part(1)`): Basic Registration up to **₹1.5 Crore**; State License **> ₹1.5 Crore to ₹50 Crore**; Central License **> ₹50 Crore** **[VERIFIED — FSSAI, 2026]**. *(Note: Pre-April 2026 limit was ₹12 lakh for Basic Registration — a critical source-date check).* |
| **4. Installed Production Capacity (kg/day)** | Even if turnover is ≤ ₹1.5 Crore, general food manufacturers exceeding **100 kg/ltr per day** require a **State License** (101 kg/ltr to 2 MT/day) or **Central License** (> 2 MT/day) **[VERIFIED — FSSAI/FoSCoS]**. |
| **5. Manufacturing Location & Number of States** | Operating manufacturing units or head offices across **multiple states** triggers a **Central License** requirement for the Head Office plus unit-level licenses **[VERIFIED — FSSAI/FoSCoS]**. |
| **6. Sales Channel (E-Commerce)** | Selling through or operating an **e-commerce food business** triggers **Central License** rules for e-commerce FBOs **[VERIFIED — FSSAI/FoSCoS]**. *(Exact applicability to third-party marketplace sellers vs. own-platform FBOs must be verified per FoSCoS KoB rules in Phase 2).* |
| **7. Import / Export Activity** | Any **import** of ingredients/food products or **100% export-oriented** operation requires a **Central License** regardless of low turnover **[VERIFIED — FSSAI/FoSCoS]**. |
| **8. Legal Constitution** | Determines mandatory entity documents: Proprietorship declaration vs. Partnership Deed vs. Certificate of Incorporation + MoA/AoA **[VERIFIED — FoSCoS]**. |
| **9. Premises Possession & Utilities** | Ownership deed or registered Rent/Lease Agreement + utility bill + potable water source (requiring chemical & bacteriological water test report for manufacturing license) **[VERIFIED — FoSCoS]**. |
| **10. Special Premises / Govt Supply** | Operating inside Central Govt premises, railways, airports, or seaports triggers **Central License** **[VERIFIED — FSSAI/FoSCoS]**. |

---

## 3. Missing Facts That Must Trigger Clarification (Never Assumptions)
If the user omits any of the following, REGULENS **must** ask before determining the pathway:
1. **Installed daily production capacity (kg/day)** — cannot be assumed from turnover alone.
2. **Annual turnover (actual or projected)** — cannot be assumed as "small" from phrasing like *"chhota business"* (small business).
3. **E-commerce / online direct-to-consumer vs. local offline sales** — may shift pathway to Central License.
4. **Import of raw materials/flavors or export of finished snacks** — overrides low turnover and mandates Central License.
5. **Single-state vs. multi-state manufacturing/warehousing** — determines Head Office Central License need.
6. **Exact product composition** — whether snacks are standard savory/namkeen or fortified/nutraceutical/proprietary food.
7. **Legal entity type** — needed to classify Proprietorship vs. Partnership vs. Pvt Ltd documents as *Applicable* vs. *Inapplicable*.
8. **Premises & water source readiness** — needed to assess Form B technical readiness.
