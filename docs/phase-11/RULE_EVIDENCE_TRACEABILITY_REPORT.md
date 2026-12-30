# REGULENS — Phase 11 Rule-to-Evidence Traceability Report

**Date:** 2026-12-30  
**Engine:** [rule_engine.py](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/backend/app/engine/rule_engine.py)

---

## 1. P1–P6 Precedence & Rule-to-Source Mapping

- **P1 (Missing Confirmed Facts):** Fails closed (`NEEDS_CLARIFICATION` / `UNRESOLVED`).
- **P2 (Source Integrity & Effective-Date Gate):** Verifies `SRC-01`, `SRC-02`, `SRC-03`, `SRC-07`, `SRC-08`, `SRC-09` are `VERIFIED`, SHA-256 intact, not `FUTURE`/`SUPERSEDED`, and `effective_date <= eval_date`.
- **P3 (Out-of-Scope Gate):** `ELIG-07` -> `SRC-08:NUTRA` and/or `SRC-09:NSF` (`ESCALATE` / `UNRESOLVED`).
- **P4 (`UQ-01` Conflict Gate):** `ELIG-03` (`SRC-01:SCH1_CENTRAL`) vs `ELIG-04`/`ELIG-06` (`SRC-02:TURNOVER_TIERS`).
- **P5 (Special Category Overrides):** `ELIG-01` -> `SRC-01:SCH1_CENTRAL` (`CENTRAL`).
- **P6 (Standard Max-Tier):**
  - `ELIG-02` -> `SRC-02:TURNOVER_TIERS` (`CENTRAL`)
  - `ELIG-04` -> `SRC-02:TURNOVER_TIERS` (`STATE`), `ELIG-05` -> `SRC-03:MFG_CAP` (`STATE`)
  - `ELIG-06` -> `SRC-02:TURNOVER_TIERS` (`BASIC`) + optional `SRC-07:ECOM_SELLER` (`marketplace_seller=True`)
