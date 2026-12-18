# GP_DESIGN_SYSTEM_INVENTORY.md — REGULENS Frontend Task 9

**Date:** 18 December 2026  
**Source:** `css/style.css` & `css/fonts.css` in GP Repository

## 1. Color Tokens (Exact Preservation)
- `--light`: `#e4e4e4` | `--dark`: `#111111` | `--blue`: `#2251ff`
- **Light Mode:** `--background: #e4e4e4`, `--text: #111111`, `--border: rgba(17, 17, 17, 0.12)`, `--pill-bg: rgba(17, 17, 17, 0.06)`, `--card-bg: #d9d9d9`
- **Dark Mode (`[data-theme="dark"]` / `html.is-dark`):** `--background: #111111`, `--text: #e4e4e4`, `--border: rgba(228, 228, 228, 0.15)`, `--pill-bg: rgba(228, 228, 228, 0.08)`, `--card-bg: #1a1a1a`

## 2. Typography Stack (Exact Preservation)
- `--font-heading`: `'Mixtape Extra Condensed', Impact, 'Arial Narrow', sans-serif` (weight `700/800/900`, `line-height: 0.82`, uppercase)
- `--font-body`: `'Neue Montreal', 'Inter', -apple-system, BlinkMacSystemFont, sans-serif` (weight `400`, `line-height: 1.3`)
- `--font-mono`: `'Gt Pressura Mono', 'Space Mono', monospace` (weight `300/400`, `0.85rem` / `0.75rem` / `0.65rem`, uppercase)
- `--font-display`: `'Mixtape', 'Neue Montreal', sans-serif` (weights `400`, `400 italic`, `500`, `600`)

## 3. Motion, Cursor & Breakpoints
- **Easing:** `cubic-bezier(0.16, 1, 0.3, 1)` (`--ease-out`), `--transition-speed: 0.35s`.
- **Custom Cursor:** `#customCursor` (`speed: 0.25`, `-7deg` on hover), disabled on `@media (hover: none), (pointer: coarse), (max-width: 1024px)`.
- **Libraries:** Lenis `1.0.42` + GSAP `3.15.0` (`ScrollTrigger`, `SplitText`, `Draggable`, `InertiaPlugin`).
- **Reduced Motion:** Must honor `@media (prefers-reduced-motion: reduce)` without altering layout geometry.
