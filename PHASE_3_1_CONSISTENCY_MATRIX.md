# PHASE_3_1_CONSISTENCY_MATRIX.md — REGULENS (Phase 3.1)

**Date:** 17 December 2026  

| Contract / Concept | Source of Truth | Referencing Documents | Status |
| :--- | :--- | :--- | :--- |
| **Document classification (5 states)** | `DOCUMENT_ENGINE_DESIGN.md` | `DATABASE_SCHEMA.md`, `API_CONTRACT.md`, `MOCK_SUBMISSION_ESCALATION_DESIGN.md`, `COMPONENT_SPECIFICATION.md` | **PASS** |
| **Evidence & provenance schema** | `DATABASE_SCHEMA.md` | `EVIDENCE_PROVENANCE_ARCHITECTURE.md`, `API_CONTRACT.md`, `COMPONENT_SPECIFICATION.md` | **PASS** |
| **18-entity DB & ER alignment** | `DATABASE_SCHEMA.md` | `ER_DIAGRAM.md`, `API_CONTRACT.md` | **PASS** |
| **Rule precedence & `UQ-01` gate** | `REGULATORY_RULE_ENGINE_DESIGN.md` | `RULE_EVALUATION_FLOW.md`, `PHASE_3_1_TEST_SPECIFICATION.md`, `FSSAI_ELIGIBILITY_RULEBOOK.md`, `TURNOVER_CAPACITY_CONFLICT_ANALYSIS.md` | **PASS** |
| **API contracts & 9 JSON examples** | `API_CONTRACT.md` | `COMPONENT_SPECIFICATION.md`, `DATABASE_SCHEMA.md`, `MOCK_SUBMISSION_ESCALATION_DESIGN.md` | **PASS** |
| **Decision reproducibility** | `EVIDENCE_PROVENANCE_ARCHITECTURE.md` | `DATABASE_SCHEMA.md`, `REGULATORY_RULE_ENGINE_DESIGN.md` | **PASS** |
| **Acyclic dependency direction** | `SYSTEM_ARCHITECTURE.md` | `COMPONENT_SPECIFICATION.md` | **PASS** |
| **Effective-date isolation (`2027-07-01` & ₹12L)** | `REGULATORY_SOURCE_REGISTER.md` | `REGULATORY_RULE_ENGINE_DESIGN.md`, `PACKAGED_SNACKS_PRODUCT_MAPPING.md`, `PHASE_3_1_TEST_SPECIFICATION.md` | **PASS** |
