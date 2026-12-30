# REGULENS — Phase 10.1 End-to-End Workflow Report

**Date:** 2026-12-30  
**Branch:** `feature/frontend-task-9-gp-replication`  
**Scope:** Backend E2E verification (`Audio/Text Intake -> ASR -> Translation -> Fact Extraction -> Confirmation -> Deterministic FSSAI Evaluation -> Decision Pack -> PDF/JSON Export`).

---

## 1. Verified Behavior (Real Backend Execution)

- **Business Context & Ownership Isolation:** Verified across `POST /api/v1/businesses`, `POST /api/v1/language/intake`, `POST /api/v1/businesses/{id}/facts`, `POST /api/v1/decision-packs`, and `GET /api/v1/decision-packs/{id}/export/{json,pdf}`. Cross-business `interaction_id` and `evaluation_id` references return `404`; cross-business pack reads/exports return `403 FORBIDDEN`.
- **Confirmation Gate:** `run_evaluation()` consumes only `BusinessFact` rows with `is_active=True` and `user_confirmed=True`. Unconfirmed extracted drafts result in `NEEDS_CLARIFICATION` / `UNRESOLVED`.
- **Deterministic FSSAI Engine:** P1–P6 precedence, `BASIC`/`STATE`/`CENTRAL` thresholds, and non-bypassable `UQ-01` (`ESCALATE` / `UNRESOLVED`) remain untouched and authoritative.
- **Decision Pack Traceability & Staleness:** `DecisionPack` persists `pack_sha256`, `normalized_facts_hash`, `rule_version_id`, `source_versions`, `rule_explanations`, `evidence_references`, `missing_facts`, `uncertain_facts`, `conflicts`, `next_steps`, and enriched fact `provenance` (`interaction_id`, `original_lang`, `raw_transcript`, `translated_en`, `confirmation_action`, `previous_value`, `confirmed_at`). Subsequent confirmed fact changes trigger `is_stale=True`.
- **PDF/JSON Export Consistency:** Both `/export/json` and `/export/pdf` validate `pack_sha256` before export (`409 INTEGRITY_ERROR` on tampering) and represent the exact same persisted `DecisionPack` snapshot.

## 2. Mocked Behavior & Unverified External Dependencies

- **Mocked:** Audio ASR and NMT calls in E2E tests use a local `ThreadingHTTPServer` (`tests/test_phase10_1_e2e_conversation.py`) simulating `AI4BHARAT_ASR_URL` and `AI4BHARAT_NMT_URL`.
- **Unverified Externally:** Live remote AI4Bharat ASR/NMT/TTS endpoints remain unverified because no external inference servers/credentials are provisioned.
