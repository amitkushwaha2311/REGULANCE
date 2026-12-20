# REGULENS Frontend Static Audit

Reproducible static verification suite for `frontend/` (26 HTML files, 3 CSS files, 4 JS files).

## Prerequisites
- Python 3.10+
- Node.js (used for `node --check` JS syntax validation and `UI_COPY` inspection)

## Run
From the repository root:

```bash
python tests/frontend/audit_frontend.py
```

## Checks Performed
- Zero Vimeo, Studio Namma, Awwwards, `<video>`, `<iframe>`, or `Organization` JSON-LD remnants.
- Zero `regulens.local`, placeholder emails, `mailto:`, `tel:`, or unadapted studio/Webflow-marketing claims.
- Zero `href="#"` links and zero unresolved `#fragment` targets.
- Contact drawer presence (`id="contact"`, `<form`, `id="closeForm"`) and truthful prototype-only submission disclosure in `frontend/js/main.js`.
- Zero broken internal `.html` links and zero missing local assets.
- All 14 localization IDs in `frontend/approach.html` and 6-language `UI_COPY` completeness (`en`, `hi`, `gu`, `mr`, `bn`, `ta`) with no client-side regex fact extractor (`parseCandidateFactsClient`) in `frontend/js/navigator.js`.
- `node --check` syntax validation on all files under `frontend/js/`.
