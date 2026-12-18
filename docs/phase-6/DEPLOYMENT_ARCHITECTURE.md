# DEPLOYMENT_ARCHITECTURE.md — REGULENS (Phase 6)

**Date:** 18 December 2026  
**Budget Priority:** ₹0 | **Local GPU:** None | **Status:** Design & Templates Only (Not Deployed)

## 1. Architecture Diagram

```mermaid
flowchart LR
    U["MSME User (Browser / Mobile)"] -->|HTTPS| CF["Cloudflare Pages\n(Future Frontend Task 9)"]
    CF -->|HTTPS API Calls| RP["Reverse Proxy / TLS Edge\n(Nginx / Cloudflare Tunnel)\nclient_max_body_size 11m"]
    RP -->|HTTP 127.0.0.1:8000| API["FastAPI Backend (1 Worker)\n/health/live & /health/ready"]
    API --> ENGINE["Deterministic Rule Engine\n+ SHA-256 Corpus"]
    API --> DB["Persistent Storage\nSQLite (Persistent Disk) OR\nManaged Free Postgres (Neon/Supabase)"]
    DB -->|Online Backup API| BAK["Encrypted / Local Backup Archive"]
```

## 2. SQLite Persistence & Migration Rule
- **Critical Rule:** SQLite MUST NOT be placed on an ephemeral container filesystem (such as Render Free or Hugging Face Spaces) in production, because restarts wipe `regulens.db` and break audit-log immutability.
- **Hackathon / Local Demo Mode:** Run on persistent local disk with `backend/app/db/backup.py`.
- **Cloud Production Path:** Either attach a persistent volume behind a single-worker reverse proxy OR migrate SQLAlchemy `DATABASE_URL` to a free managed PostgreSQL tier (Neon/Supabase) with explicit owner approval.
