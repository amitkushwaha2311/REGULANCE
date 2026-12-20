# NAVIGATOR_COMPONENT_INVENTORY.md — REGULENS Frontend Task 9, Phase 2

**Date:** 18 December 2026  

| File | Role | Notes |
| :--- | :--- | :--- |
| `frontend/approach.html` | Host page for `#regulensNavigator` | Preserves GP header, `#navMenu`, `#contactDrawer`, `.section_process`, `.section_steps`, `.section_cta`, `footer`. |
| `frontend/css/style.css` & `fonts.css` | GP exact design system | Unmodified GP CSS variables, typography, cursor, and dark-mode rules. |
| `frontend/css/regulens-navigator.css` | Navigator layout & responsive rules | Uses GP variables (`--background`, `--text`, `--border`, `--card-bg`, `--pill-bg`, `--blue`) with `991px` and `479px` breakpoints. |
| `frontend/js/main.js` | GP interactive engine | Preserves theme, preloader, custom cursor, nav, drawer, clocks, hero, scroll reveals. |
| `frontend/js/regulens-api.js` | `/api/v1/*` HTTP client | `fetch` + `AbortController` timeout + `escapeHtml()` XSS protection. |
| `frontend/js/navigator.js` | Navigator UI controller | 6-language UI copy (`en, hi, gu, mr, bn, ta`), Steps A–G DOM rendering, zero client-side eligibility decisions. |
| `frontend/assets/favicon.svg` | Local REGULENS favicon | Replaces Studio Namma CDN icon. |
| `frontend/*.html`, `work/*.html`, `news/*.html` | All 26 GP pages | Branded to REGULENS; Studio Namma trackers removed. |
