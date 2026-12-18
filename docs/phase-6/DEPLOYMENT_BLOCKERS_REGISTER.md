# DEPLOYMENT_BLOCKERS_REGISTER.md — REGULENS (Phase 6)

**Date:** 18 December 2026  

| Blocker ID | Description | Severity | Required Action Before Public Deployment |
| :--- | :--- | :--- | :--- |
| **DB-01** | SQLite cannot persist safely on Render Free / HF Spaces ephemeral filesystems | **P0** | Attach persistent volume OR migrate `DATABASE_URL` to managed Postgres (with owner approval). |
| **DB-02** | Frontend Task 9 not yet approved or implemented | **P0** | Obtain Project Owner frontend vision, design references, and explicit approval. |
| **DB-03** | Live BHASHINI ASR/NMT credentials not configured | **P1** | Register on BHASHINI portal if live voice is required; otherwise text-only mode operates. |
| **DB-04** | Reverse-proxy (`nginx_upload_limits.conf.example`) must be placed in front of Uvicorn for edge rate-limiting & pre-multipart body caps | **P1** | Configure Nginx/Cloudflare edge during authorized deployment. |
| **DB-05** | `UQ-01` (Schedule 1 `> 2 MT/day` vs. 2026 turnover band) remains legally unresolved | **Regulatory** | Keep fail-closed escalation active until FSSAI issues written clarification. |
