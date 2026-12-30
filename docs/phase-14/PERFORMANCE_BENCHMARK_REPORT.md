# REGULENS — Phase 14 Performance Benchmark Report

**Date:** 2026-12-30  
**Environment:** Windows local Python 3.13, FastAPI `TestClient`, SQLite temp DB (`tracemalloc` + `time.perf_counter`, single-request sequential run).

## 1. Measured Latencies & Memory

| Operation | Measured Latency (ms) |
|---|---|
| `POST /api/v1/businesses` | `39.89 ms` |
| `POST /api/v1/language/intake` (Hindi text + extraction) | `49.69 ms` |
| Fact Confirmation (5 facts) | `150.29 ms` |
| `POST /api/v1/evaluations` | `57.49 ms` |
| `POST /api/v1/decision-packs` | `72.15 ms` |
| `GET /api/v1/decision-packs/{id}/export/json` | `19.34 ms` |
| `GET /api/v1/decision-packs/{id}/export/pdf` (Unicode TTFont subset) | `311.69 ms` |
| `GET /api/v1/businesses/{id}/mock-application` | `24.83 ms` |

- **Python Heap Memory (`tracemalloc`):** Current `8.05 MB`, Peak `9.62 MB`.
- **Failure & Fallback Behavior:** Unconfigured AI4Bharat providers return structured fallback responses immediately without external network stalls; transient HTTP `502`/`503`/`504` or timeouts retry at most once (`max_retries=1`).
