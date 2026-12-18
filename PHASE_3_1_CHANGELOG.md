# PHASE_3_1_CHANGELOG.md — REGULENS (Phase 3.1)

**Date:** 17 December 2026  

| File Modified | Summary of Changes |
| :--- | :--- |
| `DOCUMENT_ENGINE_DESIGN.md` | Replaced conflated 5-state definition with canonical 3-attribute model (`requirement_applicability`, `upload_presence`, `validity_status`) → 5-state `checklist_state` + incomplete-fact precedence. |
| `DATABASE_SCHEMA.md` | Added API-to-DB ID mapping, `ON DELETE/UPDATE` behaviors, indexes, unique constraints, `Evidence` provenance fields, and `Decision` reproducibility fields (`normalized_facts_hash`, etc.). |
| `ER_DIAGRAM.md` | Reconciled relationships to match `DATABASE_SCHEMA.md` 1:1 (including `RegulatorySource` ↔ `Evidence`, `BusinessProfile` ↔ `UserConfirmation`/`Clarification`/`Escalation`). |
| `EVIDENCE_PROVENANCE_ARCHITECTURE.md` | Defined `Decision` ownership of `Evidence`, SHA-256 verification, source mutation versioning, and Historical Reproduction vs. Current Re-Evaluation. |
| `REGULATORY_RULE_ENGINE_DESIGN.md` | Added explicit `TIER_ORDER`, P1–P6 precedence table, P2 stale/hash gate, and P4 `UQ-01` gate before P5 special overrides. |
| `RULE_EVALUATION_FLOW.md` | Updated Mermaid flowchart to match P1–P6 precedence and `UQ-01` fail-closed routing. |
| `SYSTEM_ARCHITECTURE.md` | Rebuilt layered acyclic architecture diagram (L1–L5) confirming zero circular dependencies and zero rule logic in API/UI. |
| `COMPONENT_SPECIFICATION.md` | Added explicit Validation, Error States, Dependencies, Persistence, and Evidence/Provenance columns for all 14 modules. |
| `API_CONTRACT.md` | Added explicit DB ID mapping and all 9 required JSON request/response examples. |
| `MOCK_SUBMISSION_ESCALATION_DESIGN.md` | Aligned the 4 readiness states (`READY_FOR_USER_REVIEW`, `INCOMPLETE`, `UNRESOLVED`, `REQUIRES_HUMAN_ASSISTANCE`) with the canonical 5-state document contract. |
