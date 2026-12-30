# REGULENS — Phase 8.4 Decision Pack Export & Delivery Report

**Date:** 2026-12-21  
**Branch:** `feature/frontend-task-9-gp-replication`  
**Scope:** Backend ONLY (`backend/`, `tests/`, `docs/`). Frontend HTML/CSS/JS, regulatory rules, corpus, and deployment untouched.  
**New Dependencies:** `reportlab==5.0.1` (BSD-licensed, already present in the runtime environment) for Unicode TrueType font subset embedding (`ToUnicode` CMap).

---

## 1. API Routes & Export Formats

1. **`GET /api/v1/decision-packs/{pack_id}/export/json?business_id=...`**
   - Verifies `business_id` ownership (403 `FORBIDDEN` if mismatched, 404 `NOT_FOUND` if missing) and verifies `pack_sha256`, `normalized_facts_hash`, and `pack_version` (409 `INTEGRITY_ERROR` if tampered/corrupted).
   - Never regenerates or mutates the persisted pack.
   - Returns `application/json` with `Content-Disposition: attachment; filename="decision-pack-{pack_id}.json"`, `X-Pack-SHA256`, and `X-Pack-Version`, preserving the complete persisted structure.
2. **`GET /api/v1/decision-packs/{pack_id}/export/pdf?business_id=...`**
   - Performs the exact same ownership and SHA-256 integrity checks.
   - Renders a multi-page `%PDF-1.4` document (`application/pdf`, `Content-Disposition: attachment; filename="decision-pack-{pack_id}.pdf"`, `X-Pack-SHA256`, `X-Pack-Version`) using embedded Unicode TrueType font subsets (`PDF_UNICODE_FONT_PATH` or system `Nirmala.ttc` / Noto Sans fallback) covering English, Hindi, Gujarati, Marathi, Bengali, and Tamil.
   - Fails safely with HTTP 503 `PDF_FONT_UNAVAILABLE` if no Unicode font can be loaded; never silently replaces multilingual text with `?`.
   - Contains pack metadata, non-official disclaimer, business profile, evaluation result, confirmed/missing/uncertain facts, unresolved conflicts & escalations, traceable rule citations (`source_id`, `source_version_id`, `effective_date`, `section_ref`), document readiness & gaps, and actionable next steps.
3. **Integrity & Audit Trail**
   - `get_verified_decision_pack()` in [decision_pack_service.py](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/backend/app/services/decision_pack_service.py) is shared across `GET /decision-packs/{pack_id}`, `/export/json`, and `/export/pdf`.
   - Every successful export appends a `DECISION_PACK_EXPORTED` `AuditEvent` (`format`, `pack_id`, `decision_id`, `pack_sha256`).

---

## 2. Verification Results

- `python -m ruff check .`: `All checks passed!`
- `python -m compileall -q backend tests`: exit code `0`
- `python -m pytest -q`: `176 passed in 126.56s` (including 6-language PDF `ToUnicode` extraction verification for `en`, `hi`, `gu`, `mr`, `bn`, `ta` and 503 `PDF_FONT_UNAVAILABLE` font-failure handling)
- `git diff --check`: exit code `0`

---

## 3. Limitations & Remaining Blockers

- **Limitations:**
  - Complex Indic glyph shaping (conjuncts/ligatures) in PDF layout depends on the registered TrueType font and ReportLab's `TTFont` text engine; all base Unicode codepoints are preserved and extractable via the embedded `ToUnicode` CMap.
  - Non-Windows deployments must provide a Unicode Indic font at `PDF_UNICODE_FONT_PATH` (or install Noto Sans under `/usr/share/fonts/truetype/noto/`).
- **Remaining Blockers:**
  - Live BHASHINI ASR/NMT/TTS verification remains blocked until valid `BHASHINI_USER_ID`, `BHASHINI_ULCA_API_KEY`, and `BHASHINI_INFERENCE_API_KEY` credentials are provisioned.
