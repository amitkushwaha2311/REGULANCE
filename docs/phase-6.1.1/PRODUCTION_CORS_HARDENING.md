# PRODUCTION_CORS_HARDENING.md — REGULENS (Phase 6.1.1)

**Date:** 18 December 2026  
**Implementation:** `backend/app/core/config.py`, `.env.example`

- **Production Rules (`app_env == "production"`):**
  - Rejects empty `allowed_origins` and wildcard `"*"`.
  - Validates origin URL format (`scheme` + `netloc`, no path/query/fragment).
  - Rejects `localhost`, `127.0.0.1`, `127.*`, `::1`, and `0.0.0.0` by default (preventing the development default from silently passing in production).
  - Requires `https://` scheme for production origins.
- **Explicit Local-Testing Opt-In:** `allow_local_origins_in_production: bool = False` (`ALLOW_LOCAL_ORIGINS_IN_PRODUCTION=false` in `.env.example`) allows local HTTP testing of production mode only when explicitly enabled.
- **Credentials:** `CORSMiddleware` continues to enforce `allow_credentials=False`.
