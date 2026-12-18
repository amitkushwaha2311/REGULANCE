# REGULENS — Voice-First, Evidence-First Regulatory Navigation for Indian MSMEs

**Event:** EY Techathon 7.0 — Theme: *AI for a Billion Voices* | Problem Statement 1: *AI for Every Business*  
**Current Baseline:** Phase 6.1.1.4 (`138 passed, 0 failed` | `ruff` clean)  
**Scope:** Backend & Deterministic Regulatory Rule Engine implemented. Frontend Task 9 (1:1 GP replication plan & frontend implementation) is **approved**, with actual implementation **not yet started**.

---

## 1. Project Overview & MVP Scope
REGULENS helps Indian Micro, Small, and Medium Enterprises (MSMEs) navigate government registration and licensing journeys without guesswork.

- **Locked MVP Domain:** **FSSAI Registration & Licensing (Form A & Form B via FoSCoS)** for **Packaged-Snacks Manufacturing** in India (Food Categories `15.1` & `15.2`).
- **Supported Interface Languages:** Hindi (`hi`), Gujarati (`gu`), English (`en`), Marathi (`mr`), Bengali (`bn`), and Tamil (`ta`).
- **Budget & Hardware:** ₹0 priority, CPU-only (no local GPU required).

---

## 2. Backend Architecture
The backend is a modular, acyclic Python/FastAPI service (`backend/app/`):
- **API Gateway & Security (`main.py`, `api/v1/routes.py`, `core/security.py`):** Versioned `/api/v1/*` endpoints, `/health/live`, `/health/ready`, trusted proxy CIDR resolution, fail-closed process-local rate limiting (`429` + `Retry-After`), strict production CORS validation, and security headers.
- **Deterministic Rule Engine (`engine/rule_engine.py`, `services/evaluation_service.py`):** Pure Python P1–P6 precedence engine over user-confirmed canonical `BusinessFact` records (`BASIC < STATE < CENTRAL`). LLMs never make final eligibility decisions.
- **Evidence & Provenance (`corpus/loader.py`, `corpus/sources_2026.json`, `corpus/manifest.json`):** Trusted SHA-256 manifest verification (`CORPUS_OK`, `CORPUS_MISSING`, `CORPUS_HASH_MISMATCH`, `CORPUS_MANIFEST_INVALID`), effective-date isolation (`2027-07-01` isolated; pre-2026 ₹12L `SUPERSEDED`), and stored historical decision snapshot retrieval (`GET /api/v1/evaluations/{evaluation_id}` returns the persisted `fact_snapshot`, `normalized_facts_hash`, `rule_version_id`, `effective_date_context`, and `Evidence` records without mutating them on later source updates).
- **18-Entity Database & Safe Backup (`db/models.py`, `db/session.py`, `db/backup.py`):** SQLite (with `PRAGMA foreign_keys=ON`) / PostgreSQL-ready SQLAlchemy models, plus staged online backup and rollback-safe restore.
- **Document Readiness (`services/document_service.py`, `core/uploads.py`):** 5-state classification (`APPLICABLE`, `CONDITIONAL`, `INAPPLICABLE`, `MISSING`, `UNRESOLVED`), bounded chunked upload reading (`5 MB` docs / `10 MB` audio), magic-byte validation, and prompt-injection stripping.
- **Multilingual Adapter (`language/service.py`):** 6-language numeric/unit normalization with honest text-only fallback when BHASHINI credentials are unconfigured.
- **Audit Logging (`services/audit.py`, `core/logging.py`):** Application-layer append-only `AuditEvent` logging (`log_audit_event()` only inserts rows and no API route exposes update/delete operations; note that database-level `UPDATE`/`DELETE` triggers are not enforced on `audit_events`) and structured JSON request logs with automatic PII masking and query/token redaction.

---

## 3. Installation & Environment Configuration
1. **Python Requirement:** Python 3.11+ (verified on Python 3.13.7).
2. **Install Dependencies:**
   ```powershell
   python -m pip install -e ".[dev]"
   ```
3. **Configure Environment:**
   ```powershell
   Copy-Item .env.example .env
   ```
   Leave `BHASHINI_*` credentials blank for offline text-only fallback mode. Never commit `.env` or real secrets.

---

## 4. Local Development & Testing Commands
- **Start Local API Server:**
  ```powershell
  python -m uvicorn backend.app.main:app --reload --port 8000
  ```
- **API Documentation (OpenAPI / Swagger):** `http://127.0.0.1:8000/docs` (contract spec: `API_CONTRACT.md`)
- **Health Checks:** `GET /health/live` and `GET /health/ready`
- **Run Full Test Suite:**
  ```powershell
  python -m pytest -v
  ```
- **Run Linter:**
  ```powershell
  python -m ruff check .
  ```

---

## 5. Security, Privacy & Regulatory Boundaries
- **Mock-Submission Disclaimer:** Every readiness package includes a non-removable notice: *"NON-OFFICIAL DRAFT PREPARATION PACKAGE — NOT SUBMITTED TO FoSCoS OR APPROVED BY FSSAI."*
- **No Real Government Filing:** REGULENS **never** submits real applications to FoSCoS and **never** claims that any license or registration has been officially approved.
- **Fail-Closed Safety:** Missing facts trigger `NEEDS_CLARIFICATION`; conflicting or out-of-scope cases trigger `ESCALATE`.
- **PII & Upload Safety:** Aadhaar, PAN, phone numbers, and emails are masked in audit logs; sensitive query parameters and auth headers are redacted from request logs; uploaded documents are treated as untrusted data.

---

## 6. Known Limitations & Unresolved Items
- **`UQ-01` (Unresolved Regulatory Conflict):** Schedule 1 (`> 2 MT/day` installed capacity for Central Licensing) vs. revised `2026-04-01` turnover thresholds (`≤ ₹50 Cr`) remains legally unresolved; REGULENS intentionally fails closed (`UNRESOLVED / ESCALATE`) whenever this conflict is triggered.
- **BHASHINI Live Integration:** Live cloud BHASHINI ASR/NMT/TTS is deferred pending team credentials; the backend currently operates via honest text-only fallback.
- **Nginx Runtime Check:** `deploy/nginx.conf.example` and `deploy/nginx_upload_limits.conf.example` are verified statically; `nginx -t` must be run on the target Linux host before production deployment.
- **Frontend Workstream:** Task 9 (1:1 GP reference replication plan and frontend implementation) is **approved by the Project Owner**; actual frontend implementation has **not yet started** (see [FRONTEND_IMPLEMENTATION_PLAN.md](docs/frontend/FRONTEND_IMPLEMENTATION_PLAN.md)).
