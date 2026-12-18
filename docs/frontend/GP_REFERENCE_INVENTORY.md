# GP_REFERENCE_INVENTORY.md — REGULENS Frontend Task 9

**Date:** 18 December 2026  
**Source Repository:** `https://github.com/amitkushwaha2311/GP.git` (inspected in full)  
**Architecture Type:** Static Webflow-exported HTML5 + CSS3 + Vanilla JS (26 HTML pages + `css/` + `js/` + `netlify.toml`)

---

## 1. Complete File & Page Inventory (GP Baseline)

| Category | Count | Files |
| :--- | :--- | :--- |
| **Top-Level Pages** | 8 | `index.html`, `approach.html`, `services.html`, `work.html`, `studio.html`, `news.html`, `plans.html`, `legal.html` |
| **Case-Study Subpages (`work/`)** | 10 | `chance.html`, `heysimon.html`, `intramuros-magazine.html`, `malibou.html`, `matera.html`, `orus-energy.html`, `osol.html`, `silvr.html`, `supercomics.html`, `zefir.html` |
| **Journal Subpages (`news/`)** | 8 | `the-iconoclastic-design-abecedary-from-a-to-z-unfiltered.html`, `web-design-vs-development-stop-confusing-them.html`, `webflow-the-ultimate-guide-to-building-websites-in-2025.html`, `webflow-ux-and-seo-the-winning-trio-for-2025.html`, `why-research-is-our-obsession.html`, `wordpress-vs-webflow-old-guard-vs-new-blood.html`, `your-rebrand-starts-with-words.html`, `your-typography-sucks-stop-pretending-it-doesnt-matter.html` |
| **Stylesheets (`css/`)** | 2 | `css/fonts.css` (2,931 B), `css/style.css` (26,730 B) |
| **JavaScript (`js/`)** | 1 | `js/main.js` (15,397 B — 9 interactive modules) |
| **Config & Meta** | 3 | `netlify.toml`, `README.md`, `.gitignore` |

---

## 2. Core Interactive Features Inspected in GP
1. **Theme Toggle (`initTheme`):** Light (`#e4e4e4` / `#111111`) and Dark (`#111111` / `#e4e4e4`) via `[data-theme]` + `.is-dark` + `localStorage('darkMode')`.
2. **Preloader (`initPreloader`):** `#preloader` + `#preloaderCounter` (`0%` → `100%`) gated by `sessionStorage('loaderDisplayed')`.
3. **Custom Cursor (`initCustomCursor`):** `#customCursor` GPU-accelerated follower (`speed = 0.25`, `-7deg` rotation on `[data-cursor-hover]`, hidden on `.no-cursor` and touch/≤1024px viewports).
4. **Fullscreen 2-Column Navigation (`initNavigation`):** `#menuToggle` + `#navMenu` (`.is-open`), `ESC` close, body scroll lock.
5. **Slide-Out Contact Drawer (`initContactDrawer`):** `#contactDrawer`, `#openContact` / `[data-open-contact]`, `.contact_radio_badge` pills, `#contactForm` → `.contact_success`.
6. **Live World Clocks (`initLiveClocks`):** `#timeSwitch1..5` updating every 1s.
7. **Hero Interactions (`initHeroInteractions`):** `#heroLangSwitch` language toggle + `#heroCapsule` mouse parallax.
8. **Intro Hover Media (`initIntroHoverMedia`):** `.home_intro_hover` cycling popup images (`#hoverMediaPopup`).
9. **Scroll Reveals (`initScrollAnimations`):** `IntersectionObserver` on `.line-appear`, `.simple-appear`, `.grow-appear`, `.heading-appear` + GSAP 3.15.0 (`ScrollTrigger`, `SplitText`, `Draggable`, `InertiaPlugin`) + Lenis 1.0.42.
