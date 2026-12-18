# PHASE_5_DEMO_VALIDATION.md — REGULENS (Phase 5)

**Date:** 17 December 2026  
**Test Suite:** `tests/test_task8_acceptance_scenarios.py` (5/5 PASSED)

| Scenario | Initial / User Input | Confirmed Facts | Rule Evaluation | Document Classification & Readiness | Escalation | Result |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Changed Fact Shifts Pathway** | *Annapurna Crunch* (Pune, ₹40L, 60kg → 250kg → Dubai import) | Confirmed via `/confirm` & `/correct` | `BASIC` → `STATE` → `CENTRAL` | Dynamic Form B / IEC shift | None | **PASS** |
| **2. Missing Info & Docs** | *Shree Ganesh Namkeen* (Indore, ₹2.2 Cr, Partnership) | Turnover only → then 400kg, Partnership | `NEEDS_CLARIFICATION` → `STATE` | `DOC-11`: `MISSING`, `DOC-12`: `INAPPLICABLE`, `readiness=INCOMPLETE`, mock locked | None | **PASS** |
| **3. Conflicting Rules (`UQ-01`)** | *Kaveri Crunchies* (₹12L? / 2,500 kg/day) | All confirmed | `UNRESOLVED / ESCALATE` | Tier docs `UNRESOLVED` | `CONFLICT` (`SRC-01` + `SRC-02`) | **PASS** |
| **4. Unmet Requirement** | *Royal Bite Snacks* (Surat, ₹2.5 Cr, 500kg, residential flat, no water report) | All confirmed | `STATE` | `DOC-03`: `UNRESOLVED`, `DOC-08`: `MISSING`, `readiness=UNRESOLVED`, mock blocked | Statutory gap flagged | **PASS** |
| **5. Mandatory Escalation** | *NutriCrunch Agro* (Noida, ashwagandha + blood-sugar claim, 4 states, export) | All confirmed | `UNRESOLVED / ESCALATE` | `readiness=REQUIRES_HUMAN_ASSISTANCE` | `OUT_OF_SCOPE` (`SRC-08` / `SRC-09`) | **PASS** |
