# PROJECT_BRIEF.md — REGULENS (Phase 1)

**Project Name:** REGULENS  
**Tagline:** *Understand the business. Determine the prescribed path. Prove every important requirement.*  
**Subtitle:** Voice-first, Evidence-first Regulatory Navigation for Indian MSMEs  
**Event:** EY Techathon 7.0 — Theme: *AI for a Billion Voices* | Problem Statement 1: *AI for Every Business*  
**Phase:** Phase 1 — Challenge & Case-Pack Analysis  
**Research Date:** 2026-12-17  
**Status:** Draft for Project Owner Review (No code or architecture implementation started)

---

## 1. Epistemic Legend
To prevent fabrication or conflation of facts, every claim in Phase 1 documentation is tagged as one of:
- **[VERIFIED]**: Directly observed in authoritative public sources researched on `2026-12-17` (EY / Unstop / FSSAI / FoSCoS).
- **[ASSUMPTION]**: Working project assumption agreed for Phase 1 planning (not organizer-confirmed).
- **[PROPOSAL]**: Architect/analyst recommendation for REGULENS design and MVP scope.
- **[UNRESOLVED]**: Information missing from the workspace or official case pack that requires owner or organizer confirmation before Phase 2/3.

---

## 2. Challenge Analysis (EY Techathon 7.0 — Problem Statement 1)

### 2.1 Official Problem Statement Breakdown
Based on publicly available EY Techathon 7.0 Problem Statement 1 (*AI for Every Business*) summaries **[VERIFIED — EY / Unstop, researched 2026-12-17]**:
1. **Multilingual & Code-Mixed Voice-First Interaction:** Interpret Indian-language and code-mixed speech alongside supporting documents.
2. **Regulatory Pathway Mapping:** Understand the MSME's business requirement and determine the correct prescribed regulatory, approval, or compliance pathway using official government material.
3. **Interactive Fact-Finding:** Ask targeted clarification questions to gather missing business facts required for eligibility and fulfillment, and detect ambiguous, conflicting, or incomplete information.
4. **Simplified Explanations:** Translate complex legal/regulatory rules, conditions, and procedures into simple, accessible language.
5. **Customized Document Checklist Generation:** Produce a business-specific checklist distinguishing between applicable, conditional, inapplicable, and missing requirements.
6. **Mock Submission & Safe Escalation:** Draft a mock application/submission or escalation package from verified facts—while **never** making real government submissions, **never** issuing unsupported compliance conclusions, and **never** claiming official approval has been granted.

> **[UNRESOLVED]:** The official EY Techathon 7.0 downloadable case-pack PDF (including any organizer-supplied fictional MSME profile, exact judging rubric weights, and Round 1 submission template) is not present in the workspace. Details above reflect publicly indexed EY Techathon 7.0 PS1 descriptions.

### 2.2 Mandatory Requirements vs. Optional Enhancements
| Category | Item | Classification | Source Basis |
| :--- | :--- | :--- | :--- |
| Mandatory | Voice-first multilingual & code-mixed Indian language input | Mandatory | [VERIFIED — EY PS1] |
| Mandatory | Single prescribed regulatory journey grounded in official government sources | Mandatory | [VERIFIED — EY PS1] |
| Mandatory | Targeted clarification for missing/ambiguous/conflicting facts | Mandatory | [VERIFIED — EY PS1] |
| Mandatory | Evidence-backed document checklist (applicable / conditional / inapplicable / missing) | Mandatory | [VERIFIED — EY PS1] |
| Mandatory | Mock submission drafting (no real filing, no false approval claims) | Mandatory | [VERIFIED — EY PS1] |
| Mandatory | Human/authority escalation for unresolved or out-of-scope cases | Mandatory | [VERIFIED — EY PS1] |
| Optional | Multi-journey support (e.g., GST + Udyam + FSSAI simultaneously) | Optional / Deferred | [PROPOSAL] |
| Optional | Live FoSCoS portal integration or real e-filing | Explicitly Excluded | [VERIFIED — EY PS1 Constraint] |
| Optional | Automated PDF/form pre-fill export in regional language summary | Optional Enhancement | [PROPOSAL] |

### 2.3 Judging Criteria & How REGULENS Demonstrates Them
> **[UNRESOLVED]:** Official EY Techathon 7.0 Round 1/Finale scoring weights are not published in the workspace. Below are standard hackathon evaluation dimensions inferred from PS1 **[PROPOSAL]**:

1. **Problem-Solution Fit & MSME Accessibility:** Demonstrated via voice-first regional/code-mixed onboarding tailored to a semi-urban/rural snacks manufacturer.
2. **Regulatory Accuracy & Grounding:** Demonstrated via deterministic pathway rules backed by cited FSSAI/FoSCoS sources with effective dates (including handling the April 1, 2026 turnover threshold revision).
3. **Safety, Trust & Fail-Closed Behaviour:** Demonstrated via all 5 required demo scenarios—especially conflict detection, requirement non-compliance, and human escalation.
4. **Technical Feasibility under Constraints:** Demonstrated via a ₹0-budget, no-local-GPU architecture plan (to be finalized in Phase 2/3) that remains reliable and explainable.
5. **Clarity of User Experience:** Demonstrated via simple vernacular explanations, explicit fact confirmation before decisions, and zero jargon.

---

## 3. Problem Definition

### 3.1 One-Paragraph Problem Statement
Indian Micro, Small, and Medium Enterprises (MSMEs)—such as small-scale packaged snacks manufacturers—frequently struggle to identify which government registration or license applies to them, understand technical compliance prerequisites, and assemble accurate documentation because official portals and regulations are predominantly English-heavy, fragmented across multiple circulars, and sensitive to operational facts beyond turnover alone. Existing generic chatbots either hallucinate outdated rules or fail to ask clarifying questions, leading MSMEs to file the wrong application, face rejection or penalties, or depend on costly intermediaries. REGULENS solves this by providing a voice-first, multilingual, evidence-backed regulatory navigator that captures and confirms structured business facts, applies deterministic rules grounded in dated official FSSAI/FoSCoS sources, generates a verified document readiness checklist, drafts a safe mock submission package, and escalates ambiguous or non-compliant cases to human experts.

### 3.2 Target User Profile
- **Primary Persona [ASSUMPTION]:** Owner/operator of a micro or small **packaged snacks manufacturing unit** in India (e.g., namkeen, chips, extruded snacks, roasted/fried savories).
- **Language & Digital Profile [ASSUMPTION]:** Comfortable speaking in Hindi, Marathi, Tamil, Telugu, Bengali, or code-mixed Hinglish/regional-English; uses an entry-level Android smartphone; limited comfort with dense English legal forms on FoSCoS.
- **Compliance Context [ASSUMPTION]:** May be starting a new unit, scaling production capacity, adding a new sales channel (e.g., e-commerce/interstate), or transitioning from informal operations to formal FSSAI compliance.

### 3.3 Main User Pain Points
1. **Language & Jargon Barrier:** Official FSSAI/FoSCoS forms, Kind of Business (KoB) codes, and Schedule 4 hygiene terms are hard to parse for non-English-fluent founders.
2. **Multi-Factor Eligibility Confusion:** Owners often assume turnover alone decides Basic Registration vs. State License vs. Central License, overlooking installed daily production capacity (kg/day), e-commerce sales, import/export, or multi-state operations.
3. **Outdated & Conflicting Information Online:** Blogs and agents frequently quote superseded thresholds (e.g., the pre-April 2026 ₹12 lakh Basic Registration cap vs. the revised ₹1.5 crore cap **[VERIFIED — FSSAI Gazette Notification, effective 2026-04-01]**).
4. **Incomplete Document Readiness:** Discovering late in the process that a manufacturing unit needs a layout blueprint, machinery HP list, and NABL/recognized lab water potability report causes delays and rejections.
5. **High Cost of Mistakes:** Filing the wrong tier wastes fees/time and creates regulatory exposure; generic AI tools give confident but unverified answers.

### 3.4 Current Workflow vs. Proposed REGULENS Workflow

| Stage | Current MSME Workflow | Proposed REGULENS Workflow |
| :--- | :--- | :--- |
| **1. Discovery** | Searches YouTube/blogs or asks local consultant; gets conflicting advice. | Speaks naturally in regional/code-mixed voice; REGULENS captures business context. |
| **2. Fact Gathering** | Consultant guesses or skips edge-case questions (capacity, e-commerce, states). | REGULENS extracts structured facts, flags missing/conflicting facts, and asks targeted voice/text confirmations. |
| **3. Pathway Decision** | Relies on hearsay or outdated ₹12L rule. | Deterministic rule engine evaluates confirmed facts against dated official FSSAI/FoSCoS rules with source citations. |
| **4. Checklist & Readiness** | Receives generic PDF list; unsure which items apply to their entity type. | Generates business-specific checklist tagging each item as *Applicable*, *Conditional*, *Inapplicable*, or *Missing/Unresolved*. |
| **5. Submission & Escalation** | Submits blindly or abandons process when stuck. | Prepares a verified **Mock Submission Package** (clearly marked non-official) or triggers **Human/Authority Escalation** when blocked or conflicted. |

### 3.5 Expected Measurable User Benefits **[PROPOSAL — Targets to be validated in MVP]**
- Faster pathway clarity (minutes instead of days of fragmented searching).
- Zero silent assumptions on eligibility-critical facts (100% explicit user confirmation).
- Higher first-time document readiness before visiting FoSCoS or a Food Safety Officer/consultant.
- Clear visibility into *why* each rule applies via cited official source dates and clauses.
