# PHASE_6_1_SECURITY_VALIDATION.md — REGULENS (Phase 6.1)

**Date:** 18 December 2026  

- **Implemented & Verified:**
  - Wildcard `*` CORS rejected in `production` (`Settings`).
  - `DEBUG` log level rejected in `production` (`Settings`).
  - Ephemeral SQLite rejected in `production` (`SQLITE_PERSISTENT_MODE=true` or PostgreSQL required).
  - Invalid `TRUSTED_PROXY_HOSTS` CIDRs and `RATE_LIMIT_RPM < 1` rejected (`Settings`).
  - Security headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`) active on all HTTP responses.
  - `.env` absent; `.env.example` free of real secrets.
