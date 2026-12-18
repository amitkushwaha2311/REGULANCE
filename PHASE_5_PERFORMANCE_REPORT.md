# PHASE_5_PERFORMANCE_REPORT.md — REGULENS (Phase 5)

**Date:** 17 December 2026  
**Environment:** Windows 11, Python 3.13.7, CPU-only (no local GPU), SQLite temporary file DB, FastAPI `TestClient`.

## Measured Performance (Controlled Local Benchmark)
| Operation | Sample Size | Measured Average Latency | Notes |
| :--- | :--- | :--- | :--- |
| **Pure Rule Engine (`evaluate_rules`)** | 1,000 iterations | **0.0912 ms** | Deterministic Python, zero external calls |
| **`POST /api/v1/businesses`** | 1 cold request | **20.16 ms** | Includes DB insert + `AuditEvent` |
| **`POST /api/v1/evaluations`** | 20 requests | **19.36 ms** | Full DB read, rule eval, `Evidence` + `AuditEvent` commit |
| **`GET /api/v1/documents/checklist/{id}` (Concurrent)** | 20 requests (5 threads) | **7.76 ms** | **100% HTTP 200** (`concurrent_ok=True`) |

**Limitations:** Measured locally on SQLite; live Render Free cloud hosting will incur 30–60s cold starts after 15 min inactivity (keep local FastAPI fallback ready for live judging).
