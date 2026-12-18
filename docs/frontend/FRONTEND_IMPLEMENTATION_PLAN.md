# FRONTEND_IMPLEMENTATION_PLAN.md — REGULENS Frontend Task 9

**Date:** 18 December 2026  
**Status:** GP Reference Replication Plan & Frontend Implementation **Approved** — **Actual Implementation Not Yet Started**

---

## 1. Architecture & Directory Plan
- Create `frontend/` as a pure static HTML/CSS/Vanilla-JS site (matching GP's exact stack—zero React/Next.js rewrite so GP's GSAP, Lenis, SplitText, Webflow CSS, custom cursor, and theme engine work 1:1).
- Compatible with **Cloudflare Pages** static hosting (`TECH_STACK_DECISION.md` `ADR-02`) and local Python HTTP server (`python -m http.server 3000`) talking to FastAPI on `http://127.0.0.1:8000/api/v1/*` (already in `ALLOWED_ORIGINS`!).

## 2. Controlled Step-by-Step Implementation Plan (Post-Approval)
1. **Step 1 — Base Assets & Design System:** Copy GP `css/fonts.css`, `css/style.css`, and `js/main.js` into `frontend/`, strip Studio Namma Intellimize/Elfsight trackers, add REGULENS SVG logo/favicon, and add `js/regulens-api.js` (6-language state + `/api/v1/*` client).
2. **Step 2 — Shared Chrome & Home (`/index.html`):** Replicate GP header, `#navMenu` fullscreen overlay, `#contactDrawer` (Quick Onboarding), `#customCursor`, `#preloader`, `#modeSwitch`, and Home sections with 6-language switcher (`en, hi, gu, mr, bn, ta`).
3. **Step 3 — Interactive Navigator (`/approach.html`):** Wire business creation, voice/text input (`POST /language/transcribe` with honest text-only fallback), fact extraction & explicit confirmation (`POST /facts/{id}/confirm`), deterministic evaluation (`POST /evaluations`), 5-state document checklist + file upload (`POST /documents`, `GET /documents/checklist/{id}`), mock draft with non-official disclaimer, and escalation brief (`POST /escalations`) inside GP's exact section layout.
4. **Step 4 — Remaining 5 Top-Level Pages & Subpages:** Adapt `services.html`, `work.html` (+ 5 Demo Scenario subpages), `studio.html`, `plans.html`, `news.html` (+ regulatory source briefs), and `legal.html`.
5. **Step 5 — Visual Regression & E2E Testing:** Compare REGULENS vs. GP at Desktop (`1440x900`), Laptop (`1280x800`), Tablet (`768x1024`), and Mobile (`375x812`); verify all 5 demo scenarios end-to-end against live FastAPI; produce `FRONTEND_VISUAL_REGRESSION_REPORT.md` and `FRONTEND_TASK_9_FINAL_REPORT.md`.
