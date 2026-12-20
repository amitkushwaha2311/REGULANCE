# REGULENS — Phase 2.1.1: Static Audit Results

**Script:** `verify_phase2_1_1.py`  
**Files Scanned:** **33** (`html=26`, `css=3`, `js=4`)

## 1. Pattern Scan Results

| Pattern | Matches |
|---|---|
| `vimeo` (classes, attributes, URLs, comments, JS) | **0** |
| `placeholder_email` (`@regulens.local`, `@example.com`, `@studionamma.*`) | **0** |
| `mailto:` or `tel:` | **0** |
| `namma` / `Studio Namma` | **0** |
| `awwwards` | **0** |
| `original_social` (`instagram.com`, `behance.net`, `dribbble.com`, `linkedin.com`, `youtube.com`) | **0** |
| `org_json_ld` (`"@type": "Organization"`) | **0** |
| `<video>` or `<iframe>` | **0** |

## 2. Structural, Link & Asset Checks

| Check | Result |
|---|---|
| Empty or leaked `<title>` tags | **0** |
| Broken internal `.html` links | **0** |
| Missing local `assets/` / `css/` / `js/` references | **0** |
| Missing localization IDs in `frontend/approach.html` | **0** (all 14 present) |
| `UI_COPY` languages (`en`, `hi`, `gu`, `mr`, `bn`, `ta`) | **6 languages × 46 keys**, `missing: {}` |
| Client-side regex extractor (`parseCandidateFactsClient`) | **false** (removed) |

## 3. JavaScript Syntax (`node --check`)

- `frontend/js/main.js`: `rc=0`
- `frontend/js/regulens-api.js`: `rc=0`
- `frontend/js/navigator.js`: `rc=0`

**Verdict:** `STATIC_AUDIT_PASSED`
