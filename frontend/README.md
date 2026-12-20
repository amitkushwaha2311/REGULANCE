# REGULENS Frontend

Frontend Task 9 is approved. This branch contains the initial shared frontend foundation.

## Reference fidelity
The implementation follows the user-approved GP repository at https://github.com/amitkushwaha2311/GP:
- Preserve its visual hierarchy, typography, color system, spacing, motion language, navigation patterns and responsive behavior.
- Replace Studio Namma identity, portfolio copy and unrelated third-party widgets with REGULENS content.
- Do not redesign the site into a generic SaaS dashboard.

## Current foundation
- `css/fonts.css`: GP typography declarations, retained as a shared font layer.
- `css/style.css`: GP design-system stylesheet, with the original third-party pointer and contact-photo assets removed.
- `js/regulens-api.js`: small vanilla-JS client for the verified FastAPI endpoints. Configure the API base with `<html data-api-base="https://your-api-host/api/v1">` or `window.REGULENS_CONFIG.apiBaseUrl`; local default is `http://127.0.0.1:8000/api/v1`.

## Backend contract
The client maps only to the existing FastAPI routes. It does not extract facts with an LLM or make regulatory decisions. Facts remain unconfirmed until a user explicitly confirms them. Evaluation output must be rendered from the deterministic API response, including UQ-01 escalation states.

## Development
Run the backend separately on port 8000 and serve this directory on port 3000:
```powershell
python -m http.server 3000
```

## Scope status
Home page adaptation is now in progress on this branch. The original GP homepage structure and Webflow motion layer are retained, Studio Namma trackers and third-party portfolio media are removed, and the onboarding drawer now creates a REGULENS business profile through the verified FastAPI endpoint. Remaining pages, full six-language UI, Navigator workflow, visual regression and end-to-end validation are still in progress. No deployment is performed from this branch.
