# ASSUMPTIONS_AND_RISKS.md — REGULENS (Phase 1)

**Research Date:** 2026-12-17  

---

## 1. Working Assumptions (Must Be Validated Before/During Phase 2)

| ID | Assumption | Impact if Wrong | Validation Plan |
| :--- | :--- | :--- | :--- |
| **A-01** | Hypothetical domain is **Packaged Snacks Manufacturing** in India. | If EY case pack mandates a different MSME industry, rules & checklist must be swapped. | Check official EY Techathon 7.0 case-pack PDF when released/uploaded. |
| **A-02** | Regulatory journey is **FSSAI Registration / Licensing (FoSCoS)**. | If EY case pack specifies Udyam/GST/other, domain corpus changes. | Confirm with project owner / official case pack. |
| **A-03** | **₹0 budget** and **no local GPU** available. | Limits choice of ASR/LLM/hosting to free-tier APIs or lightweight CPU-friendly tools. | Design Phase 2/3 stack around zero-cost, CPU-only / free-tier components. |
| **A-04** | Target languages: Hindi, Hinglish, and English (plus optional 1–2 regional languages). | Additional regional languages may require extra ASR/TTS validation. | Confirm exact demo language set with project owner in Phase 2. |
| **A-05** | E-commerce seller vs. e-commerce platform KoB nuances on FoSCoS require exact circular verification. | Could misclassify a small snacks maker selling on Amazon/ONDC. | Verify exact FoSCoS KoB rules for marketplace sellers in Phase 2; fail closed (Scenario 3) until verified. |

---

## 2. Key Risks & Mitigations

| Risk ID | Risk Description | Severity | Likelihood | Mitigation Strategy |
| :--- | :--- | :--- | :--- | :--- |
| **R-01** | **Outdated Regulatory Thresholds in LLM Pretraining Data:** LLMs frequently recall the old ₹12 lakh Basic Registration limit instead of the April 1, 2026 ₹1.5 crore limit. | High | High | Never rely on LLM memory for rules. Use a deterministic rule engine + dated local corpus (`effective_date: 2026-04-01`) and explicitly flag superseded ₹12L sources. |
| **R-02** | **Code-Mixed Voice ASR Errors (Numbers & Terms):** ASR may mishear "1.5 crore" vs "15 lakh" or "250 kg" in noisy/regional speech. | High | Medium | Mandatory **read-back & explicit user confirmation** of all extracted numbers and facts before rule evaluation (FR-03, FR-04). |
| **R-03** | **Official EY Case-Pack Mismatch:** Official EY Techathon 7.0 Round 1/Finale case pack may include a specific fictional MSME profile or rubric not yet in workspace. | Medium | Medium | Keep architecture modular (rule corpus + profile schema decoupled) and mark EY-specific items `[UNRESOLVED]` until official PDF is added. |
| **R-04** | **Free-Tier API Rate Limits During Live Demo:** Zero-budget external speech/LLM APIs may throttle during judging. | High | Medium | Build deterministic rule engine & retrieval locally on CPU; support offline text/pre-recorded audio fallback if live API fails (fail-closed, never hallucinate). |
| **R-05** | **Hallucinated Legal Advice / False Approval Claims:** Generic generative responses could sound like legal certification. | Critical | Low (with guardrails) | Strict template-grounded generation, mandatory non-official disclaimers, and fail-closed escalation on Scenarios 3, 4, and 5. |

---

## 3. Unresolved Questions for Project Owner / Organizer
1. **Official EY Case Pack:** Do we have the official EY Techathon 7.0 PS1 downloadable PDF / provided fictional MSME business profile?
2. **Demo Languages:** Which exact Indian languages (beyond Hindi + Hinglish + English) should be prioritized for the live demo?
3. **E-Commerce Seller KoB Rule:** Should Phase 2 regulatory research include the specific FoSCoS circular on third-party marketplace sellers (e.g., Amazon/Flipkart/ONDC) vs. own-website D2C?
4. **Output Format Preference:** For Round 1 submission, do we need a slide-ready summary alongside the technical Phase 2/3 docs?
