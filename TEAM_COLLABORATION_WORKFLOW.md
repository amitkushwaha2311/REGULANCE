# TEAM_COLLABORATION_WORKFLOW.md — REGULENS (Phase 3)

**Date:** 17 December 2026  
**Team Size:** 3–4 Hackathon Members (using separate laptops & AI assistants)  
**Single Source of Truth:** One shared GitHub repository containing Phase 1–3 specs, `API_CONTRACT.md`, `DATABASE_SCHEMA.md`, and `REGULATORY_RULE_ENGINE_DESIGN.md`.

---

## 1. Role Ownership (4-Member Split)

| Role | Primary Ownership | Key Directories (Phase 4) |
| :--- | :--- | :--- |
| **1. RegTech & Rule Verification Lead** | Versioned FSSAI JSON/MD corpus, `RuleVersion`, Pytest scenario & conflict tests | `/rules`, `/sources`, `/tests/rules` |
| **2. Backend & DB Architect** | FastAPI routes (`API_CONTRACT.md`), SQLite/SQLAlchemy models (`DATABASE_SCHEMA.md`), Document & Mock engines | `/backend/app`, `/backend/db`, `/tests/api` |
| **3. AI & Multilingual Engineer** | BHASHINI ASR/NMT/TTS adapter, text-only fallback, NLU extractor, 30-utterance test suite | `/backend/language`, `/tests/multilingual` |
| **4. Frontend Lead *(Separate Workstream)*** | React/Next.js UI on Cloudflare Pages consuming locked `/api/v1/*` contracts | `/frontend` *(pending separate approval)* |

---

## 2. GitHub Workflow & Conflict Prevention
- **Branches:** `main` (protected, demo-ready), `dev` (integration), `feat/<role>-<short-task>` (e.g., `feat/rules-capacity-conflict`, `feat/api-evaluations`).
- **Pull Requests:** Every PR requires ≥ 1 peer review, passing `pytest` suite, and zero changes to `API_CONTRACT.md` without team sign-off.
- **No Independent Architecture:** All AI assistants must read `API_CONTRACT.md` and `DATABASE_SCHEMA.md` before generating code.
- **Integration Checkpoints:**
  1. *Checkpoint 1:* DB schema + Rule Engine passing all 5 demo scenarios via `pytest`.
  2. *Checkpoint 2:* FastAPI endpoints live + Swagger/OpenAPI verified against `API_CONTRACT.md`.
  3. *Checkpoint 3:* BHASHINI + Text-only fallback integrated + 30-utterance validation.
  4. *Checkpoint 4:* End-to-end integration with approved Frontend workstream.
- **Definition of Done (DoD):** Code + unit/contract tests passing + citations preserved + zero lint/secret leaks + PR merged to `dev`.
