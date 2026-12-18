# PHASE_6_1_1_4_CHANGELOG.md — REGULENS (Phase 6.1.1.4)

**Date:** 18 December 2026  

| File | Change |
| :--- | :--- |
| `backend/app/core/config.py` | Updated `_WHATWG_NUMERIC_LABEL_RE` from `[0-9a-fA-F]+` to `[0-9a-fA-F]*` so empty hex prefixes `0x`/`0X` are rejected. |
| `tests/test_phase6_1_1_4_empty_hex.py` | Added 8 parameterized tests for `0x`/`0X`/`example.0x`/`example.0X`/`0x.0x` rejection and `0xg`/`example.0xg`/`regulens.in` acceptance. |
| `docs/phase-6.1.1.4/*.md` | Created all 7 Phase 6.1.1.4 deliverables. |
