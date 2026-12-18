# DEMO_SCENARIOS.md — REGULENS (Phase 1)

**Research Date:** 2026-12-17  
**Domain:** FSSAI Registration / Licensing for Packaged Snacks Manufacturing (India)  
**Note:** All scenarios are **[PROPOSAL]** test/demo specifications grounded in **[VERIFIED]** FSSAI/FoSCoS rules researched on `2026-12-17`.

---

## Scenario 1: A Change in Business Information Changes the Regulatory Pathway
**Demonstrates:** Non-turnover eligibility overrides (production capacity & import/export), deterministic re-evaluation, and dynamic checklist updates.

- **Business Profile:**  
  *Annapurna Crunch*, a Proprietorship in Pune, Maharashtra, manufacturing fried banana chips and namkeen. Initial annual turnover: ₹40 lakh (projected). Initial daily capacity: 60 kg/day. Single-state local retail sales only.
- **User Input (Turn 1 — Hinglish voice):**  
  *"Main Pune mein banana chips aur namkeen banata hoon. Mera saal ka turnover lagbhag 40 lakh hai aur roz 60 kg banta hai. Sirf Pune mein dukaanon ko deta hoon."*  
  **User Input (Turn 2 — Follow-up update):**  
  *"Ek minute, humne nayi fryer machine lagayi hai, ab daily capacity 250 kg/day ho gayi hai—aur hum Dubai se seasoning flavour import karne ka soch rahe hain."*
- **Expected System Behaviour:**  
  1. Turn 1: Transcribe, extract confirmed facts (Turnover = ₹40L ≤ ₹1.5 Cr; Capacity = 60 kg/day ≤ 100 kg/day; Single-state; No import/export; Proprietorship). Determine **Basic Registration (Form A)**.
  2. Turn 2 (Part A — Capacity change to 250 kg/day): Re-run deterministic engine. Even though turnover (₹40L) is still ≤ ₹1.5 Cr, capacity (250 kg/day > 100 kg/day) shifts pathway from **Basic Registration (Form A)** to **State License (Form B)**.
  3. Turn 2 (Part B — Importing seasoning): Re-run deterministic engine. Importing food ingredients triggers the **Central License (Form B)** override regardless of turnover or capacity.
  4. Dynamically update document checklist (adding Form B technical docs: layout blueprint, machinery HP list, water test report, and IEC/import-related Central License conditions).
- **Expected Decision Status:**  
  - After Turn 1: `ELIGIBLE — BASIC REGISTRATION (FORM A)`  
  - After Capacity Change (250 kg/day): `ELIGIBLE — STATE LICENSE (FORM B)`  
  - After Import Addition: `ELIGIBLE — CENTRAL LICENSE (FORM B)`
- **Required Evidence:**  
  - FSSAI Gazette Notification `RCD-01002/1/2021-Regulatory-FSSAI-Part(1)` (effective `2026-04-01`) for turnover tiers (₹1.5 Cr / ₹50 Cr).
  - FoSCoS Manufacturing capacity threshold (100 kg/day cap for Basic Registration; 101 kg/day–2 MT/day for State License).
  - FoSCoS Mandatory Central License rule for Importers regardless of turnover.
- **Final Output:**  
  Clear vernacular explanation showing *why* the pathway changed twice despite unchanged ₹40L turnover, side-by-side diff of newly *Applicable* documents, and a non-official Mock Form B draft (or pending-readiness checklist if Form B docs are not yet ready).

---

## Scenario 2: Missing Information or Documents
**Demonstrates:** Zero silent assumptions, targeted clarification loop, and explicit 4-state document readiness classification (*Applicable / Conditional / Inapplicable / Missing*).

- **Business Profile:**  
  *Shree Ganesh Namkeen*, a Partnership firm in Indore, Madhya Pradesh, manufacturing packaged extruded corn snacks. Annual turnover: ₹2.2 Crore. Daily capacity: 400 kg/day.
- **User Input (Hindi voice):**  
  *"Hum Indore mein corn puffs banate hain aur hamara turnover 2.2 crore hai. Humein FSSAI license lena hai, mere paas mera Aadhaar aur bijli ka bill hai."*
- **Expected System Behaviour:**  
  1. Extract known facts: Location = Indore (MP), Turnover = ₹2.2 Cr, Activity = Manufacturing packaged snacks, Docs mentioned = Aadhaar, Electricity Bill.
  2. **Do NOT assume** missing facts. Ask targeted clarification questions for:
     - Daily installed production capacity (kg/day),
     - Single-state vs. multi-state operations,
     - Import/export or e-commerce activity,
     - Legal constitution (Proprietorship vs. Partnership vs. Company).
  3. Once user confirms Partnership + 400 kg/day + MP-only + no import/export/e-commerce, determine **State License (Form B)**.
  4. Generate tailored document checklist and flag missing mandatory Form B items:
     - **Applicable & Ready:** Photo ID (Aadhaar), Utility Bill.
     - **Missing / Unresolved:** Registered Partnership Deed (since entity = Partnership), Premises Rent/Ownership Deed, Processing Unit Layout Blueprint (with sq.m dimensions), Machinery & HP List, NABL/Recognized Lab Water Potability Test Report, Authority Letter nominating responsible person.
     - **Inapplicable:** Certificate of Incorporation / MoA / AoA (marked Inapplicable because entity is Partnership, not Pvt Ltd/LLP).
- **Expected Decision Status:**  
  - Before clarification: `NEEDS_CLARIFICATION (Missing Business Facts)`  
  - After clarification (with missing docs): `PATHWAY_DETERMINED: STATE LICENSE (FORM B) — DOCUMENT_READINESS_INCOMPLETE`
- **Required Evidence:**  
  - FSSAI turnover & capacity rules for State License (> ₹1.5 Cr to ₹50 Cr; 101 kg/day to 2 MT/day).
  - FoSCoS Form B Manufacturing Document Checklist (Blueprint, Equipment/HP list, Water Test Report, Partnership Deed, Authority Letter).
- **Final Output:**  
  Plain-language Hindi/English summary blocking Mock Submission generation until missing mandatory documents are marked ready, with an actionable gap list explaining what each missing document must contain (e.g., water report must cover chemical + bacteriological potability).

---

## Scenario 3: Ambiguous Eligibility or Conflicting Regulatory Evidence
**Demonstrates:** Source-date awareness, conflict detection (old ₹12L rule vs. April 2026 ₹1.5 Cr rule + e-commerce KoB ambiguity), and fail-closed escalation.

- **Business Profile:**  
  *Kaveri Crunchies*, a home-based packaged millet-chips maker in Mysuru, Karnataka. Annual turnover: ₹22 lakh. Daily capacity: 45 kg/day. Sells locally and also plans to list packaged snacks on third-party e-commerce marketplaces (e.g., Amazon/Flipkart/ONDC).
- **User Input (Code-mixed English/Kannada or Hindi):**  
  *"My turnover is 22 lakh and I make only 45 kg millet chips per day. One consultant told me Basic Registration limit is 12 lakh so I need State License, another video says limit is 1.5 crore. Also I want to sell on Amazon—does that force Central License?"*
- **Expected System Behaviour:**  
  1. **Resolve Turnover Conflict with Dated Evidence:** Explicitly flag that the ₹12 lakh Basic Registration threshold is **superseded**; effective **April 1, 2026** (Gazette Notification `RCD-01002/1/2021-Regulatory-FSSAI-Part(1)`), Basic Registration applies up to **₹1.5 Crore** (and ≤ 100 kg/day). Cite both the old rule (as outdated) and the April 2026 rule (as current).
  2. **Detect Channel Ambiguity / Potential Conflict:** Flag that while offline scale (₹22L, 45 kg/day) qualifies for Basic Registration, selling via **e-commerce** interacts with FoSCoS **E-Commerce FBO** rules (where e-commerce operators/platforms require a Central License, and marketplace seller KoB mapping depends on whether the seller is purely a manufacturer supplying an e-commerce platform vs. operating own D2C e-commerce).
  3. **Fail Closed:** Do not guess whether the seller's exact Amazon/ONDC arrangement triggers Central License or remains State/Basic under FoSCoS KoB mapping if corpus evidence is ambiguous.
- **Expected Decision Status:**  
  `AMBIGUOUS_OR_CONFLICTING_EVIDENCE — ESCALATE_FOR_VERIFICATION` (with resolved turnover tier noted separately).
- **Required Evidence:**  
  - Dated FSSAI Gazette Notification (`2026-04-01`) vs. legacy pre-2026 ₹12L reference (explicitly tagged `SUPERSEDED`).
  - FoSCoS E-Commerce FBO Central License clause + KoB mapping ambiguity note.
- **Final Output:**  
  Transparent comparison showing: (1) Why ₹12L advice is outdated as of `2026-04-01`, (2) Why e-commerce sales require KoB verification on FoSCoS before filing, and (3) A pre-filled **Escalation Brief** for FSSAI Helpdesk / Food Safety Officer to confirm the exact KoB code.

---

## Scenario 4: The Business Does Not Meet a Prescribed Requirement
**Demonstrates:** Non-compliance detection, refusal to generate a misleading "ready" mock submission, and corrective guidance.

- **Business Profile:**  
  *Royal Bite Snacks*, a Proprietorship in Surat, Gujarat, manufacturing fried potato chips. Annual turnover: ₹2.5 Crore. Daily capacity: 500 kg/day (requires **State License — Form B**). Uses untreated borewell water directly in food washing/processing without a water potability test report, and operates from a residential flat without commercial premises proof or layout separation.
- **User Input (Hindi/Hinglish voice):**  
  *"Mera chips factory hai Surat mein, 2.5 crore turnover aur 500 kg roz banta hai. Main ghar ke ground floor flat se chalata hoon, borewell ka paani use hota hai, koi water test report nahi hai aur rent agreement residential hai. Form B ready kar do."*
- **Expected System Behaviour:**  
  1. Confirm pathway: **State License (Form B)** (Turnover ₹2.5 Cr, Capacity 500 kg/day).
  2. Evaluate mandatory Form B manufacturing requirements and Schedule 4 / premises prerequisites:
     - **Missing/Non-Compliant 1:** Chemical & bacteriological **Water Test Report** from a recognized/public health lab is mandatory for manufacturing units using water as an ingredient/process medium.
     - **Missing/Non-Compliant 2:** Commercial/industrial premises possession proof and a compliant **Processing Unit Layout Blueprint** (with operation-wise zoning) are required; residential flat usage without local authority/premises compliance poses a statutory/zoning blocker.
  3. **Block Mock Submission:** Explicitly inform the user that the business **does not currently meet prescribed Form B prerequisites** and refuse to mark the application ready for submission.
- **Expected Decision Status:**  
  `REQUIREMENT_NOT_MET — BLOCKED_FROM_MOCK_SUBMISSION`
- **Required Evidence:**  
  - FoSCoS Form B Manufacturing Mandatory Document Requirements (Water Test Report, Layout Blueprint, Premises Possession Proof).
  - Schedule 4 (Food Safety and Standards Licensing & Registration Regulations, 2011) sanitary & potable water requirements.
- **Final Output:**  
  Clear, non-judgmental breakdown of the exact unmet requirements, why Form B cannot be safely prepared yet, concrete remediation steps (obtain NABL/recognized lab water potability report; verify municipal zoning / obtain compliant commercial premises & layout blueprint), and option to escalate to local Food Safety Officer.

---

## Scenario 5: A Case That Must Be Escalated to a Human or Relevant Authority
**Demonstrates:** Out-of-scope / high-risk statutory boundary detection and structured human/authority escalation.

- **Business Profile:**  
  *NutriCrunch Agro*, a Private Limited company in Noida, Uttar Pradesh, planning to manufacture **fortified, high-protein "immunity booster" extruded snacks** containing herbal extracts (ashwagandha/tulsi) and health claims on the packaging, with plans to sell across 4 states and export.
- **User Input (English/Hinglish voice):**  
  *"We are a Pvt Ltd company in Noida making immunity-boosting protein snacks with ashwagandha extracts. We want to print 'boosts immunity & controls blood sugar' on the packet, sell in 4 states, and export. Can you prepare our FSSAI registration?"*
- **Expected System Behaviour:**  
  1. Detect **multiple high-risk triggers**:
     - Multi-state + export → **Central License** domain.
     - **Novel / Proprietary / Nutraceutical / Health Supplement / Ayurvedic-food boundary** (herbal extracts + disease/therapeutic claims like *"controls blood sugar"*).
     - Health/disease-risk reduction claims on packaged food fall under strict FSSAI Advertising & Claims / Nutraceutical / Proprietary Food regulations—outside standard snacks manufacturing rules.
  2. **Fail Closed & Escalate:** Refuse to generate a standard snacks Form A/Form B mock submission.
  3. Generate a structured **Human / Authority Escalation Brief** identifying:
     - Confirmed business facts,
     - Specific regulatory triggers (Central License + Proprietary/Nutraceutical classification + prohibited/regulated therapeutic claims),
     - Recommended escalation targets: **FSSAI Central Licensing Authority / FSSAI Regulatory Compliance Division / Qualified Food Regulatory Specialist (CA/Food Technologist)**.
- **Expected Decision Status:**  
  `ESCALATE_TO_HUMAN_AND_AUTHORITY (High-Risk / Specialized Category)`
- **Required Evidence:**  
  - FoSCoS Central License mandatory categories (Manufacturers of Nutraceuticals, Health Supplements, Proprietary/Novel Foods; Exporters; Multi-state Head Offices).
  - Scope boundary rule: REGULENS MVP covers standard packaged snacks manufacturing, not nutraceutical/therapeutic claim approvals.
- **Final Output:**  
  Clear explanation of why automated self-service navigation stops here (preventing illegal health-claim labeling or wrong KoB filing), plus a downloadable/printable **Escalation Brief** ready to hand to a human expert or FSSAI helpdesk.
