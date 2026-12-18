# GP_ASSET_AND_DEPENDENCY_INVENTORY.md — REGULENS Frontend Task 9

**Date:** 18 December 2026  

## 1. External Dependencies in GP
- **Keep (Visual & Animation Parity):**
  - `lenis@1.0.42` (`lenis.min.js`) & `lenis@1.2.3` (`lenis.css`)
  - `gsap@3.15.0` (`gsap.min.js`, `ScrollTrigger.min.js`, `SplitText.min.js`, `TextPlugin.min.js`, `CustomEase.min.js`, `InertiaPlugin.min.js`, `Draggable.min.js`, `EasePack.min.js`, `Observer.min.js`)
  - `jquery-3.5.1.min.js` + Webflow runtime chunks (if needed for exact Webflow interactions)
  - `lottie-web@5.12.2`
- **Remove / Do NOT Replicate (Third-Party Studio Namma Trackers):**
  - `cdn.intellimize.co/snippet/117411627.js` (Studio Namma A/B testing tracker)
  - `elfsightcdn.com/platform.js` (Studio Namma social widget)
  - Studio Namma `og:image`, `favicon`, `webclip`, and `webflow.com` canonical links → replace with local REGULENS SVG/PNG assets in `frontend/assets/`.

## 2. Fonts & Media Assets
- **Fonts (`css/fonts.css`):** References 6 font files (`GT Pressura Mono Light`, `MixtapeExtraCondensed-ExtraBold`, `NeueMontreal-Regular`, `Mixtape-NormalSemiBold/Medium/Regular/RegularItalic`). During implementation, download/bundle locally or preserve exact `@font-face` fallbacks without broken links.
- **Images/Videos:** Replace Studio Namma portfolio imagery with local/compliant MSME packaged-snacks & regulatory UI visuals matching exact aspect ratios and CSS crop classes.
