# REQUIREMENTS.md — REGULENS (Phase 1)

**Research Date:** 2026-12-17  
**Scope:** Functional, Non-Functional, and Safety/Trust Requirements for the REGULENS MVP (FSSAI Licensing/Registration for Packaged Snacks Manufacturing).

---

## 1. Functional Requirements

### FR-01: Business Onboarding
- The system **shall** onboard a new MSME session by capturing basic business identity (legal entity type, operating state(s), and primary activity) via voice or text.
- The system **shall** store each session's business profile as a structured, editable record.

### FR-02: Multilingual Input
- The system **shall** accept user input in multiple Indian languages and code-mixed speech/text (e.g., Hindi, Hinglish, and at least one additional regional language **[ASSUMPTION — exact language set to be finalized in Phase 2]**).
- The system **shall** respond in the user's preferred language while preserving exact official English regulatory terms (e.g., *Form A*, *Form B*, *FoSCoS*, *Schedule 4*) in brackets for portal alignment.

### FR-03: Voice Transcription
- The system **shall** transcribe uploaded or recorded user voice input into text, preserving code-mixed terms, numbers (turnover, kg/day capacity), and place names.
- The system **shall** display or read back the transcription and allow the user to correct transcription errors before fact extraction is finalized.

### FR-04: Fact Extraction and User Confirmation
- The system **shall** extract structured business facts from user input (e.g., business activity, product category, annual turnover, daily production capacity, premises state(s), import/export, e-commerce channel, legal constitution).
- The system **shall** never silently assume missing or ambiguous facts; it **shall** generate targeted clarification questions for any missing required fact.
- The system **shall** require explicit user confirmation of extracted facts before running the final pathway determination.

### FR-05: Regulatory Source Retrieval
- The system **shall** retrieve regulatory rules and document requirements exclusively from a curated, versioned corpus of authoritative official sources (FSSAI regulations, Gazette notifications, FoSCoS eligibility/document lists).
- Every retrieved rule chunk **shall** carry metadata: source title, issuing authority, URL/reference, publication/effective date, and version.
- The system **shall** detect when retrieved sources contain conflicting or superseded thresholds and flag them rather than averaging or guessing.

### FR-06: Deterministic Decision Engine
- The system **shall** determine the FSSAI pathway (*Basic Registration [Form A]*, *State License [Form B]*, *Central License [Form B]*, *Ineligible / Non-Compliant*, or *Unresolved / Escalate*) using deterministic, auditable rule logic over confirmed business facts—never via unconstrained LLM guessing.
- The system **shall** evaluate non-turnover overrides (production capacity in kg/day, import/export, e-commerce FBO status, multi-state head office, Central Govt premises) alongside annual turnover.
- When required facts are missing or sources conflict materially, the decision engine **shall** fail closed (`UNRESOLVED` or `ESCALATE`) rather than outputting a tentative license tier.

### FR-07: Document Readiness
- The system **shall** generate a tailored document checklist for the determined pathway and legal constitution (e.g., Proprietorship vs. Partnership vs. Private Limited).
- The system **shall** classify every checklist item into one of four explicit states:
  1. **Applicable** (mandatory for this business profile),
  2. **Conditional** (required only if a specific condition holds, with condition stated),
  3. **Inapplicable** (not required for this profile, with reason),
  4. **Missing / Unresolved** (user has not provided/confirmed readiness, or evidence is insufficient).
- The system **shall** check user-uploaded/declared document metadata (e.g., expired water report, missing layout dimensions) and flag readiness gaps.

### FR-08: Evidence and Citations
- Every material eligibility decision, condition, and document requirement **shall** be linked to one or more supporting official source citations, including effective date.
- The system **shall** expose a plain-language explanation of *why* a rule applies based on the user's confirmed facts.

### FR-09: Mock Submission Preparation
- When all required facts are confirmed and mandatory readiness checks pass, the system **shall** generate a structured **Mock Submission Package** (mapped to Form A or Form B fields + verified document checklist summary).
- Every mock submission output **shall** display a prominent, non-removable disclaimer stating that it is a **draft preparation package only** and has **not** been submitted to FoSCoS or approved by FSSAI.

### FR-10: Escalation
- The system **shall** trigger a structured **Human / Authority Escalation** brief when:
  - Regulatory sources conflict or are ambiguous for the business's edge case,
  - The business fails a mandatory statutory prerequisite (e.g., prohibited premise/unresolvable non-compliance),
  - Fact extraction or voice transcription confidence remains low after clarification, or
  - The user's request falls outside the supported FSSAI packaged-snacks journey.
- The escalation brief **shall** summarize confirmed facts, unresolved questions, conflicting citations, and recommended next contact (e.g., State Food Safety Officer, FSSAI Helpdesk, or qualified compliance consultant).

### FR-11: Audit History
- The system **shall** maintain an immutable, timestamped audit trail per session recording: raw inputs/transcripts, extracted facts, user confirmations, rule engine inputs/outputs, cited source versions, checklist status changes, and escalation triggers.

---

## 2. Non-Functional Requirements

### NFR-01: Accuracy
- Pathway determination must be 100% deterministic for a given confirmed fact set and rule version.
- Zero unverified or fabricated regulatory clauses in user-facing outputs.

### NFR-02: Security and Privacy
- Sensitive PII (e.g., Aadhaar/PAN numbers if mentioned) **shall** be masked or minimized in logs and never used for external model training.
- Session data **shall** be isolated per user/demo session with clear data-retention boundaries.

### NFR-03: Explainability
- Every decision output **shall** include: (a) confirmed business facts used, (b) rule/threshold applied, (c) official citation with effective date, and (d) plain-language reasoning.

### NFR-04: Accessibility
- Voice-first interaction with simple, jargon-free vernacular responses and high-contrast readable text summaries for low-literacy or mobile-first MSME users.

### NFR-05: Multilingual Consistency
- Equivalent business facts expressed in different supported languages (e.g., Hindi vs. English vs. Hinglish) **shall** map to the exact same canonical fact schema and yield the exact same deterministic pathway.

### NFR-06: Reliability
- Graceful degradation if external speech or LLM APIs experience rate limits or transient timeouts; deterministic rule engine and local rule corpus must remain functional independently.

### NFR-07: Performance
- Interactive voice/text turn latency should remain responsive enough for conversational clarification **[PROPOSAL — target thresholds defined in ACCEPTANCE_CRITERIA.md]**.

### NFR-08: Zero-Budget Constraints **[ASSUMPTION]**
- Architecture **shall** prioritize ₹0 cost: no paid proprietary APIs without free tiers, no local GPU requirement, lightweight retrieval and deterministic Python/rule logic.

### NFR-09: Failure Handling
- All upstream failures (ASR failure, ambiguous NLU extraction, missing corpus citation, conflicting rules) **shall** fail closed with a clear user-facing message and escalation option—never a silent fallback to an ungrounded answer.

---

## 3. Safety and Trust Boundaries
REGULENS **MUST**:
1. **Never invent regulatory requirements** or cite non-existent circulars/forms.
2. **Never silently assume missing business facts** (e.g., assuming turnover < ₹1.5 Cr or single-state operation without asking).
3. **Distinguish** *Applicable*, *Conditional*, *Inapplicable*, and *Unresolved* requirements explicitly.
4. **Link material decisions to supporting evidence** (authoritative source + clause/page).
5. **Identify source dates and effective dates** on every regulatory claim.
6. **Flag outdated or conflicting sources** (e.g., pre-April 2026 ₹12 lakh limit vs. April 1, 2026 ₹1.5 crore limit).
7. **Fail closed when evidence is insufficient** (`UNRESOLVED` / `ESCALATE`).
8. **Never claim that an application has been officially submitted or approved.**
9. **Provide human escalation** whenever automated guidance reaches a boundary.
