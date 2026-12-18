# GP_TO_REGULENS_PAGE_MAPPING.md — REGULENS Frontend Task 9

**Date:** 18 December 2026  
**Rule:** Strict 1:1 visual, layout, section-ordering, and interaction preservation of GP. Zero Studio Namma content retained.

---

## 1. Top-Level Page Mapping (8 Pages)

| GP Page | GP Sections | REGULENS Page & Purpose | REGULENS Content / Functionality |
| :--- | :--- | :--- | :--- |
| `index.html` | `section_hero`, `section_home-video`, `section_home-intro`, `section_latest`, `section_home-services`, `section_home-clients`, `section_cta` | **Home (`/index.html`)** — REGULENS Overview & Quick Launch | Hero with 6-language toggle (`hi/gu/en/mr/bn/ta`) & capsule parallax; MSME Snacks Regulatory Showcase; Intro statement with hover media; Featured Compliance Journeys (Form A, State Form B, Central Form B, UQ-01 Escalation); Core Capabilities (`Eligibility`, `Document Readiness`, `Evidence Provenance`, `Multilingual Voice/Text`); Official Sources (`FSSAI`, `FoSCoS`, `BHASHINI`); CTA opening Navigator Drawer. |
| `approach.html` | `section_hero`, `section_intro`, `section_process`, `section_steps`, `section_cta` | **Navigator & Workflow (`/approach.html`)** — Interactive Voice/Text Compliance Navigator | Hosts the live **REGULENS Interactive Navigator** inside GP's exact `section_process` / `section_steps` layout: Step 1 Business Profile & Multilingual Input (`hi/gu/en/mr/bn/ta` voice/text) → Step 2 Fact Extraction & Explicit User Confirmation → Step 3 Deterministic Rule Evaluation (`BASIC`/`STATE`/`CENTRAL`/`UNRESOLVED`) → Step 4 5-State Document Readiness & Upload → Step 5 Mock Draft / `UQ-01` Escalation Brief. |
| `services.html` | `section_hero`, `section_intro`, `section_tools`, `section_services`, `section_quote`, `section_cta` | **Regulatory Capabilities (`/services.html`)** | Explains deterministic rule engine, 5-state document readiness (`APPLICABLE`/`CONDITIONAL`/`INAPPLICABLE`/`MISSING`/`UNRESOLVED`), evidence SHA-256 provenance, and fail-closed safety boundaries. |
| `work.html` | `section_hero`, `section_latest`, `section_projects`, `section_archives`, `section_cta` | **Demo Scenarios & Case Studies (`/work.html`)** | Showcases the **5 Required Demo Scenarios** (*Annapurna Crunch*, *Shree Ganesh Namkeen*, *Kaveri Crunchies*, *Royal Bite Snacks*, *NutriCrunch Agro*) + Packaged Snacks Categories (`15.1` & `15.2`) in GP's exact portfolio grid. |
| `studio.html` | `section_hero`, `section_intro`, `section_people`, `section_values`, `section_cta` | **About REGULENS & Safety (`/studio.html`)** | Mission (*Voice-first, Evidence-first for Indian MSMEs*), zero-GPU/₹0 architecture, strict non-filing & non-LLM-decision safety principles. |
| `plans.html` | `section_hero`, `section_intro`, `section_packs`, `section_side-cta`, `section_smart`, `section_cta` | **FSSAI Licensing Tiers (`/plans.html`)** | Compares **Basic Registration (Form A, ≤ ₹1.5 Cr & ≤ 100 kg/day)**, **State License (Form B, > ₹1.5 Cr–₹50 Cr or 101 kg–2 MT/day)**, and **Central License (Form B, > ₹50 Cr / Import-Export / Multi-State)** with April 1, 2026 effective dates & `UQ-01` notice. |
| `news.html` | `section_hero is-news`, `section_news`, `section_cta` | **Regulatory Updates & Sources (`/news.html`)** | Live/corpus-backed view of `SRC-01`–`SRC-09`, `2026-04-01` active turnover revision, retired ₹12L notice, and upcoming `2027-07-01` Labelling Amendment advisory. |
| `legal.html` | `section_hero`, `section_intro` (x7) | **Disclaimers, Privacy & Trust (`/legal.html`)** | Non-official draft disclaimer (never submits to FoSCoS / never claims FSSAI approval), PII masking policy, SHA-256 source provenance, and human escalation policy. |

## 2. Subpages (`work/*.html` & `news/*.html`)
- `work/*.html` (10 pages → 5 primary Demo Scenarios + 5 Packaged Snacks / Special Category guides: *Bhujia & Namkeen*, *Potato Chips*, *Gathiya*, *Mixture & Chivda*, *E-Commerce vs. Marketplace Seller*).
- `news/*.html` (8 pages → 8 authoritative FSSAI regulatory briefs matching `SRC-01`–`SRC-09` and `UQ-01`).
- **Slide-out Contact Drawer (`#contactDrawer`):** Adapted to **Quick Business Onboarding / Escalation Request** (`POST /api/v1/businesses` or `POST /api/v1/escalations`) preserving exact `.contact_radio_badge` pills and `.contact_success` animation.
