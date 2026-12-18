# WHATWG_NUMERIC_HOST_VALIDATION.md — REGULENS (Phase 6.1.1.4)

**Date:** 18 December 2026  
**Implementation:** `backend/app/core/config.py`

- Updated `_WHATWG_NUMERIC_LABEL_RE = re.compile(r"^(?:0[xX][0-9a-fA-F]*|[0-9]+)$")`.
- Because `*` matches zero or more hex digits, `0x` and `0X` (and domains ending in `.0x` / `.0X`) are rejected as WHATWG numeric labels.
- Non-hex labels starting with `0x` such as `0xg` and `example.0xg` do **not** match because `g` is outside `[0-9a-fA-F]`, preserving valid DNS hostnames.
