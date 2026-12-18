# PERFORMANCE_AND_CAPACITY_ASSESSMENT.md — REGULENS (Phase 6)

**Date:** 18 December 2026  

## 1. Historical Development Measurements (Phase 5 Local SQLite)
- `evaluate_rules` (1,000 runs): `0.0912 ms` avg
- `POST /api/v1/businesses`: `20.16 ms`
- `POST /api/v1/evaluations` (20 runs): `19.36 ms` avg
- `GET /api/v1/documents/checklist/{id}` (20 concurrent, 5 threads): `7.76 ms` avg, 100% HTTP 200

*(Note: Development measurements only—not production benchmarks.)*

## 2. Capacity & SQLite Reconsideration Threshold
- **Single-Worker SQLite Limit:** Run `--workers 1` with SQLite to prevent multi-process write-lock contention (`database is locked`).
- **When to Migrate to PostgreSQL:** Migrate when sustained concurrent write traffic exceeds ~10–20 writes/sec, when multi-instance horizontal scaling is required, or when deploying on ephemeral-disk PaaS (Render Free / HF Spaces).
- **Resource Envelope (CPU-only):** ~150–250 MB RAM for FastAPI + SQLAlchemy + 1 worker; temp disk headroom ≥ 100 MB for Starlette multipart spooling.
