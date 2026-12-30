# REGULENS — Regulatory Limitations & Disclaimers

1. **Unresolved Conflict `UQ-01`:** When `installed_capacity_kg_day > 2000` (> 2 MT/day, `SRC-01` Central) while `annual_turnover_inr <= 50_000_000` (<= ₹50 Cr, `SRC-02` Basic/State), or installed vs. actual production crosses 2 MT/day, REGULENS **fails closed** (`ESCALATE` / `UNRESOLVED`) and blocks `RESOLVED` bypasses (`409 NON_BYPASSABLE_CONFLICT`).
2. **Corpus Scope:** Covers packaged-snacks manufacturing (Cat `15.1` / `15.2`) under `rv_2026_12_17` (`SRC-01`–`SRC-04`, `SRC-06`–`SRC-09`, `SRC-01-LEGACY-12L`). `SRC-05` and `SRC-10` are absent and not fabricated.
3. **Out-of-Scope Gate (P3):** Nutraceutical/therapeutic claims (`SRC-08`) and non-specified ingredients (`SRC-09`) fail closed to `ESCALATE`.
4. **Non-Official Disclaimer:** All outputs, Decision Packs, and Mock Form A/B drafts are preparation aids only — **not** FoSCoS submissions, FSSAI approvals, or legal advice.
