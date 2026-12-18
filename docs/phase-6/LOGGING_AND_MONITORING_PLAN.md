# LOGGING_AND_MONITORING_PLAN.md — REGULENS (Phase 6)

**Date:** 18 December 2026  
**Implementation:** `backend/app/core/logging.py`, `backend/app/main.py`

## 1. Structured JSON Request Logging
Every HTTP request emits a single-line JSON log containing:
`timestamp` (UTC ISO-8601), `severity`, `correlation_id` (`X-Request-ID`), `route`, `method`, `status_code`, `duration_ms`, and `message` (passed through `mask_pii_text()`).
- **Privacy Guarantee:** Request bodies, tokens, passwords, and raw uploaded documents are never logged.

## 2. Free / Zero-Budget Monitoring Targets
- **HTTP 4xx/5xx & Latency:** Parse stdout JSON logs (`status_code >= 500`, `duration_ms`).
- **DB & Corpus Availability:** Poll `GET /health/ready` every 60s via free UptimeRobot/cron (when deployed).
- **Upload Failures & Disk:** Alert on `413` / `422` spikes and host disk usage > 80%.
- **Restarts & CPU/RAM:** Track process uptime via host/Render metrics.
