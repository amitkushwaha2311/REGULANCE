# NAVIGATOR_KNOWN_LIMITATIONS.md — REGULENS Frontend Task 9, Phase 2

**Date:** 18 December 2026  

1. **Headless Browser Visual Screenshots:** `playwright` is not installed in the current environment; live pixel-level visual regression screenshots across the 5 viewports remain pending browser verification.
2. **Live BHASHINI Audio Transcription:** Backend runs in honest text-only fallback mode until team BHASHINI credentials are configured in `.env`.
3. **Subpage Copy Adaptation:** `approach.html` hosts the full live REGULENS Navigator and top-level page titles/meta are updated, while deep editorial body copy on secondary GP subpages (`work/*.html`, `news/*.html`) retains placeholder structural layout for Phase 3 content polish.
4. **CDN Fonts & GSAP Scripts:** GP's `fonts.css` and `index.html` still reference `cdn.prod.website-files.com` for Webflow/GSAP/fonts (offline environments without internet fall back to `Inter`/`Impact`/`Space Mono` system fonts).
