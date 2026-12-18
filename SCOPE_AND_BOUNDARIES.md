# SCOPE_AND_BOUNDARIES.md — REGULENS (Phase 1)

**Research Date:** 2026-12-17  
**Purpose:** Define strict product boundaries so REGULENS remains a focused, evidence-first regulatory navigator rather than a generic chatbot.

---

## 1. Core Positioning
REGULENS is a **single-journey, voice-first, evidence-first regulatory navigator** for Indian MSMEs.  
It is **not** a general-purpose government Q&A chatbot, **not** a broad compliance search engine, and **not** an automated e-filing bot.

---

## 2. Single Demonstrated Regulatory Journey
- **Selected Journey [ASSUMPTION]:** **FSSAI Registration / Licensing (Form A & Form B)** via the Food Safety Compliance System (**FoSCoS**), specifically scoped to **Packaged Snacks Manufacturing** in India.
- **Why this journey:**
  - High MSME relevance across India.
  - Rich multi-factor eligibility logic (turnover + daily production capacity + e-commerce + import/export + multi-state operations), proving that turnover alone is insufficient.
  - Clear, verifiable document readiness requirements (layout blueprint, machinery HP list, water potability test report, entity constitution proof).
  - Real-world regulatory transition in 2026 (April 1, 2026 threshold revision **[VERIFIED]**), making source-date verification and conflict handling genuinely meaningful.

---

## 3. What REGULENS WILL Do (In Scope)
1. Accept multilingual and code-mixed voice/text inputs describing a packaged snacks manufacturing business.
2. Transcribe voice input and allow user review/correction.
3. Extract structured business facts and ask targeted clarification questions for any missing, ambiguous, or conflicting facts.
4. Require explicit user confirmation of the business fact sheet before pathway determination.
5. Evaluate confirmed facts using a **deterministic rule engine** backed by dated, authoritative FSSAI/FoSCoS sources.
6. Distinguish *Basic Registration (Form A)*, *State License (Form B)*, *Central License (Form B)*, *Non-Compliant/Blocked*, and *Unresolved/Escalate*.
7. Generate a tailored document checklist classifying every item as *Applicable*, *Conditional*, *Inapplicable*, or *Missing/Unresolved*.
8. Validate declared document readiness (e.g., presence, validity/recency such as water test report, required technical contents).
9. Generate a clearly labeled **Mock Submission Package** when eligible and ready.
10. Produce a structured **Human/Authority Escalation Brief** when rules conflict, facts remain unresolved, or requirements are not met.
11. Maintain an auditable decision and evidence log per session.

---

## 4. What REGULENS WILL NOT Do (Out of Scope)
1. **No Live Government Submissions:** Will never log into FoSCoS, submit real Form A/Form B applications, process government fees, or claim official approval.
2. **No Legal Advice / Compliance Certification:** Will never issue legally binding opinions or guarantee inspection approval.
3. **No Generic Multi-Domain Chatbot:** Will not answer arbitrary questions about GST, Income Tax, Labour Laws, EPFO, Pollution Control (PCB), Legal Metrology, or trademark registration in the MVP (beyond flagging if a user asks about them as out-of-scope/escalation).
4. **No Silent Assumptions:** Will never guess turnover, production capacity, or sales channels when unstated.
5. **No Uncited Regulatory Claims:** Will never output a rule, fee, or document requirement without a linked, dated official source.
6. **No Paid Cloud / Local GPU Dependencies [ASSUMPTION]:** Will not rely on paid enterprise APIs or local GPU hosting for the hackathon MVP.

---

## 5. Hackathon MVP vs. Future Versions

| Capability | Hackathon MVP (In Scope) | Future Versions (Deferred) |
| :--- | :--- | :--- |
| **Regulatory Domain** | FSSAI Registration & Licensing (Packaged Snacks Manufacturing) | GST, Udyam, Legal Metrology, State PCB, Trademark, Exports (APEDA/IEC) |
| **Languages** | 2–3 core Indian languages + code-mixed English **[PROPOSAL]** | Pan-India 10+ scheduled languages with regional dialect tuning |
| **Document Handling** | User-declared readiness + metadata/OCR check on sample docs **[PROPOSAL]** | Full automated vision verification of blueprints & NABL lab PDFs |
| **Submission Output** | Mock Form A / Form B JSON + printable/readable draft summary | Assisted human-in-the-loop FoSCoS pre-fill extension (with explicit user OTP/action) |
| **Escalation** | Structured escalation brief + authority/helpdesk contact guidance | Direct ticket handoff to empaneled CA/CS or FSSAI facilitation desk |
| **Audit Trail** | Session-level JSON/Markdown decision & citation log | Persistent multi-year compliance renewal & modification tracker |
