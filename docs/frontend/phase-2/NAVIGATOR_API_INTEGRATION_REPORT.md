# NAVIGATOR_API_INTEGRATION_REPORT.md — REGULENS Frontend Task 9, Phase 2

**Date:** 18 December 2026  
**Client:** `frontend/js/regulens-api.js` (`window.RegulensAPI`)  
**Configurable Base URL:** `window.REGULENS_API_BASE` or `localStorage.getItem('regulens_api_base')` (defaults to `http://127.0.0.1:8000/api/v1`, 15s `AbortController` timeout, zero hardcoded production URLs or secrets).

## Endpoints Integrated & Verified Live
| Endpoint | Client Method | Live Integration Status |
| :--- | :--- | :--- |
| `GET /health/ready` | `checkHealthReady()` | **Verified Live** (`ready`) |
| `POST /api/v1/businesses` | `createBusiness()` | **Verified Live** (`201`) |
| `GET /api/v1/businesses/{id}` | `getBusiness()` | **Verified Live** (`200` + `404` envelope) |
| `PATCH /api/v1/businesses/{id}` | `patchBusiness()` | Implemented per schema |
| `POST /api/v1/businesses/{id}/facts` | `createFacts()` | **Verified Live** (`201`) |
| `POST /api/v1/facts/{id}/confirm` | `confirmFact()` | **Verified Live** (`200`) |
| `POST /api/v1/facts/{id}/correct` | `correctFact()` | **Verified Live** (`200`) |
| `POST /api/v1/language/transcribe` | `transcribeAudio()` | Integrated (`FormData`) |
| `POST /api/v1/language/translate` | `translateText()` | **Verified Live** (`glossary_preserved: true`) |
| `POST /api/v1/language/synthesize` | `synthesizeSpeech()` | **Verified Live** (`tts_available: false` fallback) |
| `POST /api/v1/evaluations` | `runEvaluation()` | **Verified Live** (`BASIC` → `STATE`) |
| `GET /api/v1/evaluations/{id}` | `getEvaluation()` | **Verified Live** (`200`) |
| `POST /api/v1/documents` | `uploadDocument()` | **Verified Live** (PDF `201 VALID`) |
| `GET /api/v1/documents/checklist/{id}` | `getChecklist()` | **Verified Live** (`INCOMPLETE`) |
| `POST /api/v1/escalations` | `createEscalation()` | **Verified Live** (`201`) |
| `GET /api/v1/escalations/{id}` | `getEscalation()` | **Verified Live** (`200`) |
