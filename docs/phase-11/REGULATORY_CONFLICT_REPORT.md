# REGULENS — Phase 11 Regulatory Conflict Report

**Date:** 2026-12-30

---

## 1. Non-Bypassable Conflict Handling (`UQ-01`)

- **Unresolved Regulatory Question (`UQ-01`):** When `installed_capacity_kg_day > 2000` (> 2 MT/day) while `annual_turnover_inr <= 50_000_000` (<= ₹50 Cr), or when installed capacity vs. actual production crosses the 2 MT/day boundary, `SRC-01:SCH1_CENTRAL` (Central) conflicts with `SRC-02:TURNOVER_TIERS` (Basic/State).
- **Behavior:** P4 fails closed (`pathway_tier="ESCALATE"`, `status="UNRESOLVED"`), flags `is_conflict_flag=True` on both `Evidence` records (`SRC-01` and `SRC-02`), and creates an `Escalation(trigger_type="CONFLICT")`.
- **Safeguard:** Neither LLMs nor silent heuristics resolve `UQ-01`.
