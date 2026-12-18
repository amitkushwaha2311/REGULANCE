# CORS_VALIDATION_ROOT_CAUSE.md — REGULENS (Phase 6.1.1.2)

**Date:** 18 December 2026  
**File:** `backend/app/core/config.py` (`Settings.validate_production_safety`)

## Root Cause
The previous validator used `urlparse(origin)` and checked only `scheme`, `netloc`, `path`, `query`, `fragment`, and `hostname` loopback membership. It did not:
- Reject `username` / `password` or `"@"` in `netloc` (allowing `https://user:pass@example.com`, `https://@example.com`),
- Validate explicit port syntax or `1..65535` range (allowing `https://example.com:bad`, `https://example.com:99999`, `https://example.com:0`),
- Validate DNS hostname syntax or reject whitespace/malformed IPv6 brackets.
