# IMPLEMENTATION_BACKLOG.md — REGULENS (Phase 3)

**Date:** 17 December 2026  
**Note:** Execution backlog for Phase 4+ (ordered by dependency). Do NOT execute until project owner approves Phase 3.

---

## Implementation Sequence & Backlog

| Order | Epic / Task | Owner | Depends On | Acceptance Criteria |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Repo & Environment Setup** (folder structure, `.env.example`, `pyproject.toml`, SQLite init) | Backend Lead | Owner Approval | Repo boots cleanly on CPU-only Python 3.11+ at ₹0 cost. |
| **2** | **Versioned Source & Rule Corpus** (`SRC-01`–`SRC-10` JSON/YAML + SHA-256 hashes) | RegTech Lead | Task 1 | All sources dated; `2026-04-01` active; `2027-07-01` marked `FUTURE`; ₹12L marked `SUPERSEDED`. |
| **3** | **Database Models & Audit Logger** (18 SQLAlchemy entities) | Backend Lead | Task 1 | Migrations/tables create cleanly; `AuditEvent` masks PII. |
| **4** | **Deterministic Rule Engine + Evidence Linker** | RegTech + Backend | Tasks 2, 3 | 100% pass on 5 demo scenarios + `UQ-01` 2 MT/day conflict test. |
| **5** | **Document Readiness & Mock/Escalation Engine** | Backend Lead | Task 4 | 5-state classification + non-official disclaimer on all mock drafts. |
| **6** | **FastAPI v1 Endpoints** (`API_CONTRACT.md`) | Backend Lead | Tasks 3, 4, 5 | OpenAPI schema matches `API_CONTRACT.md`; contract tests pass. |
| **7** | **Multilingual Service (BHASHINI + Text Fallback + Unit Normalizer)** | AI Engineer | Task 6 | 30-utterance test dataset passes across `hi, gu, en, mr, bn, ta`. |
| **8** | **Security Hardening & End-to-End Acceptance Suite** | All | Tasks 6, 7 | Upload validation, prompt-injection tests, and full 5-scenario E2E pass. |
| **9** | **Frontend Workstream** *(Separate Approval Gate)* | Frontend Lead | Owner Frontend Approval | Consumes `/api/v1/*` on Cloudflare Pages. |
