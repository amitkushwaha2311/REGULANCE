# HOSTING_PLATFORM_COMPARISON.md — REGULENS (Phase 6)

**Date:** 18 December 2026  

| Dimension | Option A: Render Free + Neon/Supabase Free Postgres | Option B: Hugging Face Spaces (CPU Basic) | Option C: Self-Hosted Single VM / Local + Cloudflare Tunnel (Demo) |
| :--- | :--- | :--- | :--- |
| **Advantages** | Auto GitHub deploy, managed HTTPS, 750 free hrs/mo | 2 vCPU, 16 GB RAM, ₹0 | Full SQLite persistence, zero cold starts, ₹0 on existing machine |
| **Disadvantages** | **Sleeps after 15 min inactivity (30–60s cold start)**; ephemeral disk | **Ephemeral 50 GB disk**; Space sleeps when idle | Requires host uptime during demo/use |
| **Free-Tier Limits** | 750 hrs/mo; ephemeral FS | Concurrent active Space caps | Local hardware / bandwidth |
| **SQLite Compatibility** | **Unsafe** on Render ephemeral disk (must use Postgres) | **Unsafe** on ephemeral disk | **Safe** (persistent local disk + `backup.py`) |
| **Security** | Managed TLS, encrypted env vars | Managed TLS, Space secrets | Reverse proxy TLS (`nginx_upload_limits.conf.example`) |
| **Migration Difficulty** | Low (SQLAlchemy URL swap to Postgres) | Medium | Lowest (native current stack) |
| **Operating Cost** | **₹0** | **₹0** | **₹0** |

**Recommendation:** Use **Option C (Local/Persistent Host)** for live hackathon judging reliability (zero cold starts, safe SQLite persistence), and **Option A (with managed Postgres)** if deploying publicly at ₹0.
