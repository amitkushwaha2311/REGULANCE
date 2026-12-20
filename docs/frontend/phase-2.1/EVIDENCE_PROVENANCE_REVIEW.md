# REGULENS — Frontend Task 9, Phase 2.1: Evidence & Provenance Review

**Branch:** `feature/frontend-task-9-gp-replication`  
**Files:** `frontend/js/navigator.js`, `frontend/js/regulens-api.js`, `frontend/approach.html`

## 1. Defect Identified in Phase 2

In the prior implementation, `navigator.js` contained a client-side `parseCandidateFactsClient()` regex extractor that parsed user utterances into candidate facts and submitted them without full backend text-to-fact provenance. This risked:
- Maintaining a second, unofficial extraction engine in the browser.
- Presenting regex-derived numbers as verified evidence.
- Obscuring the boundary between free-form user notes and backend-stored structured facts.

## 2. Phase 2.1 Remediation

1. **Removed `parseCandidateFactsClient()`:** Verified `hasRegexExtractor: false` in `frontend/js/navigator.js`. No client-side regex extraction remains.
2. **Honest Text-Note Logging + Structured Fact Fallback:**
   - Free-form text entered in `#regUtteranceInput` is logged in the session interaction history with an explicit notice (`regTextLimitationNote`) explaining that the current backend does not expose a dedicated text-interaction persistence or automated NLU fact-extraction endpoint.
   - Users enter structured business facts explicitly via the structured-fact form (`POST /api/v1/businesses/{id}/facts`), where every fact starts unconfirmed and requires explicit user confirmation (`POST /api/v1/facts/{id}/confirm`) or correction (`POST /api/v1/facts/{id}/correct`).
3. **Zero Fabricated Provenance:**
   - The frontend does not fabricate interaction IDs, evidence references, or confidence scores.
   - Regulatory eligibility decisions come exclusively from `POST /api/v1/evaluations` and `GET /api/v1/evaluations/{id}`.
   - UQ-01 (Schedule 1 installed capacity vs. turnover-band conflict) remains `UNRESOLVED` whenever triggered by the deterministic backend rule engine.

## 3. Backend Contract Boundary

No backend routes or schemas were modified in Phase 2.1 (`git diff --name-only backend/ tests/` is empty). The documented limitation regarding text-utterance persistence remains honestly surfaced in the UI.
