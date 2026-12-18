# EMPTY_HEX_HOST_ROOT_CAUSE.md — REGULENS (Phase 6.1.1.4)

**Date:** 18 December 2026  
**File:** `backend/app/core/config.py`

## Reproduced Before Fix
`validate_production_origin(..., allow_local_in_prod=False)` accepted `https://0x`, `https://0X`, `https://example.0x`, and `https://example.0X`.

## Root Cause
`_WHATWG_NUMERIC_LABEL_RE` used `0[xX][0-9a-fA-F]+` (requiring at least one hex digit after `0x`). In WHATWG URL parsing (e.g., Node.js / browsers), an empty hex prefix `0x` / `0X` parses as `0` (`0.0.0.0`), bypassing unspecified-IP restrictions.
