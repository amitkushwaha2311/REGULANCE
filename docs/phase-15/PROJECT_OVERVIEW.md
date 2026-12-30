# REGULENS — Project Overview (EY Techathon 7.0 — PS1)

**Project:** REGULENS — Voice-First, Evidence-First Regulatory Navigation for Indian MSMEs  
**Tagline:** Understand the business. Determine the prescribed path. Prove every important requirement.

---

## 1. Problem Statement & Target Users
Indian MSME packaged-snacks manufacturers (FSSAI Food Categories `15.1` and `15.2`) struggle to determine whether they require **Form A (Basic Registration)** or **Form B (State / Central License)** due to overlapping turnover thresholds, installed production capacity limits, multi-state/import-export triggers, and multi-language barriers. Generic chatbots guess missing facts or hallucinate compliance conclusions.

## 2. Proposed Solution
REGULENS combines:
1. **Six-Language Intake (`hi`, `gu`, `en`, `mr`, `bn`, `ta`):** Accepts regional voice/text descriptions, extracts candidate business facts with deterministic unit normalization, and **never** lets unconfirmed drafts enter eligibility evaluation.
2. **Deterministic FSSAI Rule Engine:** Evaluates confirmed facts using P1–P6 precedence against a SHA-256-verified regulatory corpus (`rv_2026_12_17`) with fail-closed conflict detection (`UQ-01`).
3. **Evidence-Backed Decision Pack & Application Readiness:** Generates immutable, SHA-256-verified Decision Packs (JSON + Unicode PDF), 5-status document checklists (`REQUIRED`, `PROVIDED`, `VERIFIED`, `REJECTED`, `NOT_APPLICABLE`), non-official Form A/B mock drafts, and human escalation workflows.

## 3. Business Value
- Prevents misclassified FSSAI filings and rejected applications caused by unverified assumptions.
- Preserves full auditability from original regional-language utterance to statutory source citation.
- Operates under a **₹0-first, no-local-GPU** architecture with honest offline fallbacks.
