# PHASE_6_1_1_3_CHANGELOG.md — REGULENS (Phase 6.1.1.3)

**Date:** 18 December 2026  

| File | Change |
| :--- | :--- |
| `backend/app/core/config.py` | Replaced `_is_valid_hostname` with `_parse_canonical_ipv4`, `_is_valid_dns_hostname`, and strict IPv6/IPv4/DNS dispatch in `validate_production_origin()`. |
| `tests/test_phase6_1_1_3_cors_hosts.py` | Added 24 parameterized tests for numeric IPv4 bypasses, canonical public IPs, DNS domains with digits, loopback rejection, and dev/opt-in preservation. |
| `docs/phase-6.1.1.3/*.md` | Created all 8 Phase 6.1.1.3 deliverables. |
