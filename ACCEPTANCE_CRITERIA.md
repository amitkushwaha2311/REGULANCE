# ACCEPTANCE_CRITERIA.md — REGULENS (Phase 1)

**Research Date:** 2026-12-17  
**Important Note:** All numeric targets below are **[PROPOSAL]** MVP acceptance criteria for Phase 2/3 evaluation—**not** measured results. No system has been built or benchmarked in Phase 1.

---

## 1. Proposed MVP Acceptance Criteria

| Dimension | Proposed MVP Target **[PROPOSAL]** | Measurement Method |
| :--- | :--- | :--- |
| **1. Correct Pathway Determination** | **100%** accuracy on the canonical test suite covering Basic Registration (Form A), State License (Form B), Central License (Form B), Blocked, and Escalate cases. | Automated unit/integration tests on the deterministic rule engine across all 5 demo scenarios + edge cases. |
| **2. Evidence Coverage** | **100%** of material eligibility decisions, thresholds, and mandatory checklist items linked to a dated, authoritative source citation. | Automated schema check verifying non-empty `source_id`, `effective_date`, and `clause_ref` on every decision output. |
| **3. Multilingual Consistency** | **100%** identical canonical fact extraction and pathway output when equivalent business profiles are given in English, Hindi, or Hinglish. | Paired multilingual test cases (same profile in 3 language variants → assert identical canonical JSON & decision status). |
| **4. Missing-Information Detection** | **100%** detection of omitted required facts (turnover, kg/day capacity, state count, import/export, e-commerce, entity type) without silent assumptions. | Ablation tests removing 1–3 facts per profile → assert `NEEDS_CLARIFICATION` status and targeted question generation. |
| **5. Document Checklist Accuracy** | **100%** precision on *Applicable / Conditional / Inapplicable / Missing* classification for Proprietorship, Partnership, and Pvt Ltd snacks manufacturers. | Golden checklist comparison against verified FoSCoS Form A & Form B document lists. |
| **6. Escalation Correctness** | **100%** escalation trigger rate on conflicting-rule, unmet-prerequisite, and specialized/out-of-scope scenarios (Scenarios 3, 4, 5); **0%** false-ready mock submissions. | Adversarial & boundary test suite verifying fail-closed behaviour (`ESCALATE` or `BLOCKED`). |
| **7. Completion Time** | End-to-end guided session (onboarding → confirmation → pathway + checklist) in **≤ 5 minutes** for a typical user flow. | Timed dry-run walkthroughs during Phase 4 evaluation (to be measured, not assumed). |
| **8. User Comprehension** | **≥ 85%** comprehension score in pilot/jury walkthroughs (user can correctly state which license applies, why, and what is missing). | Structured 3-question comprehension check during MVP user/peer testing. |

---

## 2. Release Gate for Future Implementation (Phase 3/4)
No MVP build will be considered demo-ready unless:
1. All **5 Required Demo Scenarios** pass end-to-end without manual overrides.
2. Zero uncited regulatory claims appear in any generated response.
3. Every Mock Submission output carries the non-official draft disclaimer.
