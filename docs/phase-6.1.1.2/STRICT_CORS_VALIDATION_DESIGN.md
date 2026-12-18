# STRICT_CORS_VALIDATION_DESIGN.md — REGULENS (Phase 6.1.1.2)

**Date:** 18 December 2026  
**Implementation:** `backend/app/core/config.py` (`validate_production_origin`)

## Validation Rules in `production`
1. Reject empty strings, any whitespace, and `"*"` wildcards.
2. Parse via `urllib.parse.urlsplit`; reject malformed URLs and unbalanced IPv6 brackets.
3. Reject `username`, `password`, or `"@"` in `netloc` (covers empty credential delimiters like `https://@example.com`).
4. Reject any non-empty `path`, `query`, or `fragment`.
5. Validate explicit port syntax (`isdigit()`) and enforce `1 <= port <= 65535`.
6. Validate hostname as either a valid IP (`ipaddress.ip_address`) or valid RFC-style DNS label sequence (`_DNS_LABEL_RE`, no `..`, ≤ 253 chars).
7. Reject `localhost`, `127.*`, `::1`, and `0.0.0.0` unless `ALLOW_LOCAL_ORIGINS_IN_PRODUCTION=true` is explicitly set.
8. Require `https` scheme (except `http` on explicitly opted-in local origins).
9. Preserve `CORSMiddleware(allow_credentials=False)` in `backend/app/main.py`.
