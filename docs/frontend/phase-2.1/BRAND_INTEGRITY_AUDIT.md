# REGULENS — Frontend Task 9, Phase 2.1: Brand Integrity Audit

**Branch:** `feature/frontend-task-9-gp-replication`  
**Scope:** All 26 HTML pages under `frontend/`, `frontend/css/`, and `frontend/js/`  

## 1. Initial Audit Findings (Before Remediation)

An automated scan (`audit_leaks.py`) across all 26 HTML pages, CSS, and JS files identified:
- `namma_or_studio`: **661** matches (Studio Namma branding, titles, metadata, copy)
- `social_or_awwwards`: **342** matches (original social links and Awwwards ribbons)
- `phone_or_email`: **130** matches (original studio telephone numbers and email addresses)
- `json_ld`: **26** matches (original organization JSON-LD schemas)
- `third_party_media`: **1,828** matches (Studio Namma-hosted videos, Vimeo embeds, and external media)

## 2. Remediations Applied

1. **Brand & Metadata Replacement (`clean_brand_media.py`):**
   - Replaced Studio Namma brand references, page titles, descriptions, and navigation/footer copy across all 26 HTML files with truthful REGULENS content (without inventing addresses, phone numbers, awards, or testimonials).
   - Replaced all 26 JSON-LD blocks with a truthful `SoftwareApplication` schema for REGULENS (`RegulatoryNavigationApplication`).
   - Replaced original `mailto:` and `tel:` links with `navigator@regulens.local` and removed personal contact details.
2. **Awwwards Ribbon & Vimeo Comment Cleanup (`remove_awwwards_vimeo.py`):**
   - Removed all 26 `.ribbon` (`awwwardsDark` / `awwwardsLight`) embed blocks across all 26 HTML files.
   - Removed the dead commented-out `initVimeoBGVideo()` block referencing `player.vimeo.com` in `frontend/index.html`.
3. **Media & Visual Fallback (`frontend/css/style.css`, `frontend/js/main.js`, HTML pages):**
   - Replaced `<video>` and Vimeo `<iframe>` elements with `.reg-media-fallback` static containers using local `assets/regulens-editorial.svg`, preserving container dimensions and `prefers-reduced-motion` behavior.
   - Updated hover media references in `frontend/js/main.js` to use `assets/regulens-editorial.svg`.
   - Retained Webflow CDN CSS/JS/font links where required to preserve the exact GP visual design system.

## 3. Post-Remediation Verification (`verify_phase2_1.py`)

| Check | Result |
|---|---|
| HTML files scanned | **26** |
| `namma` / `studio namma` matches | **0** |
| `awwwards` matches | **0** |
| `vimeo_player` matches | **0** |
| `studio_social` matches | **0** |
| `<video>` / `<iframe>` tags | **0** |
| Empty or leaked `<title>` tags | **0** |
| Broken internal `.html` links | **0** |
| Missing local `assets/` / `css/` / `js/` references | **0** |
