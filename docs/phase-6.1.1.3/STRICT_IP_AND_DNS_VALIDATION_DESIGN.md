# STRICT_IP_AND_DNS_VALIDATION_DESIGN.md — REGULENS (Phase 6.1.1.3)

**Date:** 18 December 2026  
**Implementation:** `backend/app/core/config.py` (`_parse_canonical_ipv4`, `_is_valid_dns_hostname`, `validate_production_origin`)

1. **Bracketed IPv6 (`[...]`):** Parsed strictly via `ipaddress.IPv6Address`; loopback (`::1`) and unspecified (`::`) rejected unless `ALLOW_LOCAL_ORIGINS_IN_PRODUCTION=true`.
2. **Canonical IPv4 (`_parse_canonical_ipv4`):** Requires 4 dot-separated decimal parts, zero leading zeros (`0` allowed, `0177` rejected), `ipaddress.IPv4Address` parse, and `str(ip_obj) == host`. Loopback (`127.0.0.0/8`) and unspecified (`0.0.0.0`) rejected by default.
3. **DNS Hostnames (`_is_valid_dns_hostname`):** Validates `_DNS_LABEL_RE` and length ≤ 253, and rejects if `labels[-1]` matches `_WHATWG_NUMERIC_LABEL_RE` (`^(?:0[xX][0-9a-fA-F]+|[0-9]+)$`) or if all labels match it. Legitimate DNS domains with digits inside non-TLD labels (`api2.regulens.in`, `v1-2026.portal.regulens.org`) remain accepted.
