# FRONTEND_API_INTEGRATION_MATRIX.md — REGULENS Frontend Task 9

**Date:** 18 December 2026  
**Backend Contract:** [API_CONTRACT.md](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/API_CONTRACT.md) (`/api/v1/*`)

| UI Workflow / Component | Backend Endpoint | Request / Interaction | UI Behaviour & Safety Rule |
| :--- | :--- | :--- | :--- |
| **Quick Onboarding / Business Profile** | `POST /api/v1/businesses`, `GET / PATCH /businesses/{id}` | `{business_name, operating_states, preferred_lang}` | Stores `business_id` in session; never invents missing fields. |
| **6-Language Audio / Text Input** | `POST /api/v1/language/transcribe`, `POST /language/translate`, `POST /language/synthesize` | `lang IN {hi,gu,en,mr,bn,ta}` | If `fallback_used=true`, displays honest text-only input & inline transcript editor; preserves numbers/units. |
| **Fact Extraction & Confirmation Gate** | `POST /api/v1/businesses/{id}/facts`, `POST /facts/{id}/confirm`, `POST /facts/{id}/correct` | Explicit user click per extracted fact | Rule evaluation blocked/unconfirmed until user confirms; edits use `/correct`. |
| **Deterministic Eligibility Evaluation** | `POST /api/v1/evaluations`, `GET /evaluations/{id}` | `{business_id, eval_date}` | Displays `BASIC` / `STATE` / `CENTRAL` / `NEEDS_CLARIFICATION` / `ESCALATE`, `Evidence[]` with `effective_date`, and `UQ-01` conflict notice verbatim. |
| **Regulatory Sources & Rules** | `GET /api/v1/sources`, `GET /api/v1/rules` | Read-only | Powers `news.html` & evidence drawer (`SRC-01`–`SRC-09`, `2027-07-01` isolated). |
| **5-State Document Readiness & Upload** | `GET /api/v1/documents/checklist/{id}`, `POST /api/v1/documents` | Multipart `file` (≤5MB) + `declared_ready` | Renders `APPLICABLE`, `CONDITIONAL`, `INAPPLICABLE`, `MISSING`, `UNRESOLVED`; handles `413`/`422` errors cleanly. |
| **Mock Submission & Escalation** | `GET /api/v1/documents/checklist/{id}` (`mock_submission`), `POST /api/v1/escalations` | Triggered only when `READY_FOR_USER_REVIEW` or `CONFLICT`/`OUT_OF_SCOPE` | Always renders `NON_OFFICIAL_DISCLAIMER`; never claims FoSCoS filing or FSSAI approval. |
