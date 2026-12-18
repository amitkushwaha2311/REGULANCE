# PHASE_1_REPORT.md — REGULENS Phase 1 Completion Report

**Project:** REGULENS — *Voice-first, Evidence-first Regulatory Navigation for Indian MSMEs*  
**Event:** EY Techathon 7.0 — Problem Statement 1: *AI for Every Business*  
**Phase:** Phase 1 — Challenge & Case-Pack Analysis  
**Research Date:** 2026-12-17  
**Author Role:** Solution Architect, Product Analyst & RegTech Researcher  

---

## 1. Executive Summary
Phase 1 has converted the EY Techathon 7.0 Problem Statement 1 (*AI for Every Business*) into a concrete, evidence-grounded, zero-budget MVP specification for **REGULENS**, scoped to **FSSAI Registration / Licensing (FoSCoS)** for **Indian packaged snacks manufacturing MSMEs**.

Key Phase 1 findings:
1. **Regulatory Freshness Matters [VERIFIED]:** Effective **April 1, 2026** (FSSAI Gazette Notification `RCD-01002/1/2021-Regulatory-FSSAI-Part(1)`), FSSAI Basic Registration turnover cap increased from the legacy **₹12 lakh** to **₹1.5 crore** (with State License from **> ₹1.5 crore to ₹50 crore**, and Central License **> ₹50 crore**). Because older web content still cites ₹12 lakh, REGULENS's source-dating and conflict-flagging design is essential.
2. **Turnover Alone Is Insufficient [VERIFIED]:** For packaged snacks manufacturers, daily production capacity (> 100 kg/day triggers State License; > 2 MT/day triggers Central License), import/export activity, multi-state head offices, e-commerce FBO status, and specialized/nutraceutical product claims can override turnover-based eligibility.
3. **Strict Safety Boundaries:** REGULENS is designed as a deterministic, fail-closed navigator—never a generic chatbot, never making silent assumptions, never fabricating citations, and never claiming official FoSCoS submission or approval.

---

## 2. Deliverables Index (All 8 Phase 1 Documents)
1. [PROJECT_BRIEF.md](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/PROJECT_BRIEF.md) — Challenge analysis, problem definition, target user, workflows, expected benefits.
2. [REQUIREMENTS.md](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/REQUIREMENTS.md) — 11 Functional Requirements (FR-01–FR-11), 9 Non-Functional Requirements (NFR-01–NFR-09), and 9 Safety/Trust Boundaries.
3. [SCOPE_AND_BOUNDARIES.md](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/SCOPE_AND_BOUNDARIES.md) — Strict in-scope/out-of-scope boundaries and MVP vs. future roadmap.
4. [USER_JOURNEY.md](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/USER_JOURNEY.md) — End-to-end voice-first flow, 10 FSSAI business facts, and 8 clarification triggers.
5. [DEMO_SCENARIOS.md](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/DEMO_SCENARIOS.md) — Detailed specifications for all 5 required demo scenarios.
6. [ACCEPTANCE_CRITERIA.md](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/ACCEPTANCE_CRITERIA.md) — Proposed MVP targets (clearly labeled as proposals, not measured results) and release gates.
7. [ASSUMPTIONS_AND_RISKS.md](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/ASSUMPTIONS_AND_RISKS.md) — Working assumptions, risk register with mitigations, and unresolved questions.
8. [PHASE_1_REPORT.md](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/PHASE_1_REPORT.md) — Executive summary, traceability matrix, citations, checklist, and Phase 2 readiness recommendation.

---

## 3. Requirements Traceability Matrix (RTM)

| EY PS1 Requirement [VERIFIED] | REGULENS Feature / Requirement ID | Demo Scenario(s) |
| :--- | :--- | :--- |
| **Multilingual & code-mixed Indian-language voice/text processing** | FR-01 (Onboarding), FR-02 (Multilingual), FR-03 (Voice Transcription), NFR-04 (Accessibility), NFR-05 (Multilingual Consistency) | Scenario 1 (Hinglish), Scenario 2 (Hindi), Scenario 3 (Code-mixed), Scenario 4 (Hinglish) |
| **Correct regulatory pathway mapping from official sources** | FR-05 (Source Retrieval), FR-06 (Deterministic Decision Engine), FR-08 (Evidence & Citations), NFR-01 (Accuracy) | Scenario 1 (Tier shifts: Basic → State → Central), Scenario 2 (State License) |
| **Interactive fact-finding; detect missing, ambiguous, or conflicting info** | FR-04 (Fact Extraction & User Confirmation), NFR-09 (Failure Handling), Safety Boundaries #2 & #6 | Scenario 2 (Missing capacity/entity/docs), Scenario 3 (Old ₹12L vs. 2026 ₹1.5 Cr + e-commerce ambiguity) |
| **Simplified explanations in easy-to-understand language** | FR-02 (Vernacular + bracketed English terms), NFR-03 (Explainability), NFR-04 (Accessibility) | All 5 Scenarios |
| **Customized document checklist (applicable / conditional / inapplicable / missing)** | FR-07 (Document Readiness), Safety Boundary #3 | Scenario 1 (Dynamic checklist diff), Scenario 2 (4-state classification), Scenario 4 (Unmet Form B docs) |
| **Mock submission drafting (no real filing, no false approvals)** | FR-09 (Mock Submission Preparation), FR-11 (Audit History), Safety Boundary #8 | Scenario 1 (Mock Form B), Scenario 4 (Blocked from Mock Submission) |
| **Safe escalation for unresolved, non-compliant, or specialist cases** | FR-10 (Escalation), Safety Boundaries #7 & #9 | Scenario 3 (Conflicting/ambiguous KoB), Scenario 4 (Unmet prerequisite), Scenario 5 (Nutraceutical/health claims + multi-state export) |

---

## 4. Authoritative Sources & Research Log (Researched 2026-12-17)
1. **EY Techathon 7.0 — Problem Statement 1 (*AI for Every Business*):** Publicly indexed EY / Unstop problem overview (Theme: *AI for a Billion Voices*; Registration deadline: `2027-01-15`; Round 1 window: `~2027-01-17`; Grand Finale: `2027-03-15`).
2. **FSSAI Turnover & Tier Revision (Effective `2026-04-01`):** FSSAI Gazette Notification No. `RCD-01002/1/2021-Regulatory-FSSAI-Part(1)` (Basic Registration up to ₹1.5 Crore; State License > ₹1.5 Crore to ₹50 Crore; Central License > ₹50 Crore).
3. **FSSAI / FoSCoS Eligibility & Capacity Criteria:** Official FoSCoS (`foscos.fssai.gov.in`) / FSSAI (`fssai.gov.in`) manufacturing capacity thresholds (General food manufacturing: ≤ 100 kg/ltr per day for Registration; 101 kg/ltr to 2 MT/day for State License; > 2 MT/day for Central License) and mandatory Central License categories (Importers, Exporters, E-commerce FBOs, Multi-state Head Offices, Nutraceutical/Novel/Proprietary Foods).
4. **FoSCoS Form A & Form B Document Requirements:** Official FSSAI / FoSCoS manufacturing checklist (Form B, Layout Blueprint with dimensions, Machinery & HP list, Food category list, Water Potability Test Report [chemical & bacteriological], Authority Letter, Photo ID, Premises Possession Proof, Entity Constitution Proof).

---

## 5. Unresolved Questions & Risks Summary
- **Unresolved #1:** Official EY Techathon 7.0 downloadable case-pack PDF (any organizer-provided fictional MSME profile and exact scoring rubric) is not yet in the workspace.
- **Unresolved #2:** Exact target Indian languages beyond Hindi/Hinglish/English for the live demo.
- **Unresolved #3:** Exact FoSCoS Kind of Business (KoB) circular nuances for small snacks manufacturers selling via third-party e-commerce marketplaces (to be verified in Phase 2).
- **Top Risks:** LLM pretraining bias toward the superseded ₹12 lakh limit (`R-01`), code-mixed ASR numeric errors (`R-02`), and free-tier API throttling during live demos (`R-04`).

---

## 6. Phase 1 Completion Checklist
- [x] Workspace inspected (empty prior to Phase 1; no code or architecture modified).
- [x] Challenge analysis & mandatory vs. optional requirements completed (`PROJECT_BRIEF.md`).
- [x] Problem definition, target user, current vs. proposed workflows documented (`PROJECT_BRIEF.md`).
- [x] Scope, explicit exclusions, and MVP vs. future boundaries defined (`SCOPE_AND_BOUNDARIES.md`).
- [x] FSSAI regulatory journey & non-turnover fact triggers analyzed (`USER_JOURNEY.md`).
- [x] All 5 required demo scenarios fully specified (`DEMO_SCENARIOS.md`).
- [x] Functional (FR-01–FR-11), Non-Functional (NFR-01–NFR-09), and Safety Boundaries documented (`REQUIREMENTS.md`).
- [x] Measurable MVP acceptance criteria proposed without fabricating measured results (`ACCEPTANCE_CRITERIA.md`).
- [x] Assumptions, risks, and unresolved questions logged (`ASSUMPTIONS_AND_RISKS.md`).
- [x] Requirements Traceability Matrix & authoritative citations compiled (`PHASE_1_REPORT.md`).
- [x] Zero application code, UI, or backend files created.

---

## 7. Recommendation: Can Phase 2 Research Begin?
**Recommendation: YES — Ready for Phase 2 (Regulatory Corpus & Architecture Research), pending Project Owner approval.**

Phase 1 has established clear boundaries, deterministic requirements, and 5 concrete test/demo scenarios. Before starting Phase 2, the project owner should confirm:
1. Whether to proceed with **FSSAI Packaged Snacks Manufacturing** as the locked MVP domain (or supply an official EY case-pack PDF if available).
2. Which **2–3 Indian languages** to prioritize for voice/text testing.

*Waiting for explicit approval from the project owner before beginning Phase 2.*
