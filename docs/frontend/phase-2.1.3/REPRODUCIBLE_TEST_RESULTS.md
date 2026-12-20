# REGULENS — Phase 2.1.3: Reproducible Test Results

**Repository:** `amitkushwaha2311/REGULANCE`  
**Branch:** `feature/frontend-task-9-gp-replication`  
**Date:** 2026-12-20

## 1. Reproducible Frontend Static Audit (Committed in Repository)

- **Script:** `tests/frontend/audit_frontend.py` (using `html.parser.HTMLParser` for structural checks; documented in `tests/frontend/README.md`)
- **Command:** `python tests/frontend/audit_frontend.py`
- **Files Scanned:** **33** (`html=26`, `css=3`, `js=4`)
- **Results:**
  - `vimeo`: **0**
  - `regulens_local`: **0**
  - `placeholder_email`: **0**
  - `mailto_or_tel`: **0**
  - `namma`: **0**
  - `awwwards`: **0**
  - `original_social`: **0**
  - `org_json_ld`: **0**
  - `video_or_iframe`: **0**
  - `href_hash`: **0**
  - `misleading_contact_claim`: **0**
  - `studio_or_webflow_claims`: **0**
  - `EMPTY_OR_LEAKED_TITLES`: **0**
  - `FRAGMENT_MISMATCHES`: **0**
  - `MISSING_CONTACT_FORM`: **0**
  - `BROKEN_INTERNAL_LINKS`: **0**
  - `MISSING_LOCAL_ASSETS`: **0**
  - `CONTACT_HANDLER_VERIFIED`: **True** (`e.preventDefault()`, `"Prototype Notice — Not Sent"`, `form.reset()`, `b.classList.remove('is-selected')`, `isSubmitting`, `submitBtn.disabled = true`)
  - `MISSING_APPROACH_IDS`: **0** (all 14 localization IDs present in `frontend/approach.html`)
  - `NODE_CHECK` (`main.js`, `navigator.js`, `regulens-api.js`, `regulens-home.js`): all **`rc=0`**
  - `UI_COPY_CHECK`: `{"langs":["en","hi","gu","mr","bn","ta"],"enKeyCount":46,"missing":{},"hasRegexExtractor":false}`
  - **Overall Verdict:** `STATIC_AUDIT_PASSED`

## 2. Backend Regression Suite

- **Command:** `python -m pytest -q`
- **Result:** **138 passed in 15.66s** (0 failed, 0 skipped; backend code and regulatory rules untouched).

## 3. Live FastAPI + `RegulensAPI` Integration Test

- **Command:** `uvicorn backend.app.main:app --host 127.0.0.1 --port 8000` + `test_fe_api_live.mjs`
- **Result:** `ALL_FE_API_INTEGRATION_CHECKS_PASSED` (exit code `0`; temporary `regulens.db` cleaned up).

## 4. Not Executed

- **Browser Visual / Interactive DOM Testing:** Not executed because Playwright is not installed in this environment.
