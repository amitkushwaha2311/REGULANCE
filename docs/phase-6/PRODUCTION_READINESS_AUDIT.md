# PRODUCTION_READINESS_AUDIT.md — REGULENS (Phase 6)

**Date:** 18 December 2026  

## Prioritized Production Readiness Matrix

| ID | Severity | Finding | Current Status |
| :--- | :--- | :--- | :--- |
| **PR-01** | **P0** | Ephemeral disks on free PaaS (Render Free / HF Spaces) wipe local SQLite data on restart | **OPEN (Blocker)** — Mitigated by PostgreSQL migration path or persistent volume host (`DEPLOYMENT_ARCHITECTURE.md`) |
| **PR-02** | **P0** | Frontend Task 9 & Live BHASHINI credentials not yet authorized/implemented | **OPEN (Deferred by Owner)** |
| **PR-03** | **P1** | Missing `/health/live` and `/health/ready` endpoints | **RESOLVED in Phase 6** (`backend/app/main.py`) |
| **PR-04** | **P1** | Missing production config rejection of wildcard CORS / `DEBUG` level | **RESOLVED in Phase 6** (`backend/app/core/config.py`) |
| **PR-05** | **P1** | Missing reverse-proxy `client_max_body_size` before Starlette multipart spooling | **TEMPLATE READY** (`deploy/nginx_upload_limits.conf.example`) |
| **PR-06** | **P1** | No in-app per-IP rate-limiting middleware (relies on reverse proxy / Cloudflare) | **OPEN (Blocker for direct public exposure without Nginx/Cloudflare)** |
| **PR-07** | **P2** | Missing structured JSON request logs & correlation IDs | **RESOLVED in Phase 6** (`backend/app/core/logging.py`) |
| **PR-08** | **P2** | Missing online SQLite backup & restore utility | **RESOLVED in Phase 6** (`backend/app/db/backup.py`) |
| **PR-09** | **P3** | `PyMuPDF` (if added later for OCR) carries AGPL-3.0; prefer `pypdf` (BSD) | **DOCUMENTED** |
