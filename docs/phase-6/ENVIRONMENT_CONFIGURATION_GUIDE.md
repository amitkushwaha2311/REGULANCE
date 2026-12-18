# ENVIRONMENT_CONFIGURATION_GUIDE.md — REGULENS (Phase 6)

**Date:** 18 December 2026  
**Source:** `backend/app/core/config.py`, `.env.example`

## 1. Environment Variables
- `APP_ENV`: `development | staging | production` (default: `development`)
- `LOG_LEVEL`: `DEBUG | INFO | WARNING | ERROR` (default: `INFO`; `DEBUG` rejected in `production`)
- `DATABASE_URL`: SQLAlchemy connection string (default: `sqlite:///./regulens.db`)
- `ALLOWED_ORIGINS`: JSON list of permitted CORS origins (wildcard `*` rejected in `production`)
- `TRUSTED_PROXY_HOSTS`: JSON list of restricted proxy IPs (default: `[]`)
- `RATE_LIMIT_RPM`: Target per-session/IP limit (`60`)
- `MAX_DOC_UPLOAD_BYTES` (`5242880`), `MAX_AUDIO_UPLOAD_BYTES` (`10485760`)
- `BHASHINI_*`: Optional; leave blank for text-only fallback. Never commit `.env`.

## 2. Startup Commands
- **Development:** `python -m uvicorn backend.app.main:app --reload --port 8000`
- **Production (1 worker for SQLite safety):** `python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --workers 1`
