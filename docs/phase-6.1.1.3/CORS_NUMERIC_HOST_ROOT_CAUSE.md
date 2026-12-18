# CORS_NUMERIC_HOST_ROOT_CAUSE.md — REGULENS (Phase 6.1.1.3)

**Date:** 18 December 2026  
**File:** `backend/app/core/config.py`

## Reproduced Bypasses (Before Fix)
All five numeric hostnames passed `validate_production_origin(..., allow_local_in_prod=False)`:
- `https://127.1`
- `https://2130706433`
- `https://0177.0.0.1`
- `https://0x7f000001`
- `https://1.2.3.999`

## Root Cause
`_is_valid_hostname()` fell back to `_DNS_LABEL_RE = ^[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?$` whenever `ipaddress.ip_address(host)` raised `ValueError`. Because DNS labels can contain digits and `x`, numeric/octal/hex/abbreviated IPv4 forms were accepted as DNS hostnames and bypassed loopback checks.
