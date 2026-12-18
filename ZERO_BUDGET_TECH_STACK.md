# ZERO_BUDGET_TECH_STACK.md — REGULENS (Phase 2)

**Research Date:** 17 December 2026  
**Constraints:** ₹0 monetary budget priority; NO local GPU available; text-only fallback mandatory if speech APIs fail.

---

## 1. Service-by-Service Verification Matrix

| Layer | Candidate | Free Allowance **[VERIFIED]** | Key Limitations | Billing / Credit Card | Commercial Restrictions | Fallback |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Frontend Hosting** | **Cloudflare Pages** *(Preferred over Vercel Hobby)* | Unlimited static sites/bandwidth on Free plan | Static/edge assets; server logic kept in Python backend | No credit card required for basic Pages | Permitted for broader/commercial demos (unlike Vercel Hobby) | Local dev / GitHub Pages |
| **Frontend Hosting (Alt)** | **Vercel Hobby** | Generous free hobby deployments | **Strictly personal, non-commercial use only** **[VERIFIED]** | No card for Hobby | **No commercial use** (risk of suspension if commercial) | Cloudflare Pages |
| **Backend Hosting** | **Render Free Web Service** | **750 free instance hours/month** **[VERIFIED]** | **Sleeps after 15 min inactivity** (30–60s cold start); **ephemeral filesystem** (wipes on restart) **[VERIFIED]** | No card required for free web service | Evaluation/demo friendly | Local FastAPI run on demo laptop |
| **Backend / Demo Hosting (Alt)** | **Hugging Face Spaces (CPU Basic)** | **2 vCPU, 16 GB RAM, 50 GB non-persistent disk** **[VERIFIED]** | Active compute space quota limits; sleeps if idle long-term; non-persistent disk **[VERIFIED]** | No card required | Depends on Space/model licenses | Render Free / Local |
| **Backend Framework** | **Python FastAPI + Pydantic** | 100% Free & Open Source (MIT) | CPU-only | None | Commercial use permitted | N/A |
| **Database** | **SQLite** (local file) or **Turso / Neon Free** | SQLite = 0 cost, built into Python | Ephemeral on Render/HF restarts unless backed up or paired with free managed Postgres (Neon/Supabase) | SQLite = None | MIT / Public Domain | JSON file store for demo |
| **Multilingual Speech/NMT** | **BHASHINI API** | Free PoC tier (`hi, gu, en, mr, bn, ta`) **[VERIFIED]** | Strict rate limits (`429`); PoC/non-commercial terms **[VERIFIED]** | None (requires portal approval) | Non-commercial/PoC only | **Text-only mode** + Browser Web Speech |
| **Document Processing** | **PyMuPDF (`fitz`) / `pdfplumber`** | Free & Open Source | CPU-only text extraction (no heavy local OCR GPU) | None | AGPL/MIT (check `pypdf`/MIT for commercial) | Manual metadata checklist |

---

## 2. Recommended MVP Technical Stack (Phase 3 Target)
- **Frontend:** Next.js / React static export hosted on **Cloudflare Pages** (avoids Vercel Hobby commercial restriction).
- **Backend:** **Python FastAPI** (deterministic rule engine + evidence retriever + audit logger) hosted on **Render Free** (or local laptop during live judging to avoid 30–60s cold-start risk!).
- **Database:** **SQLite** (session + audit log) + versioned **JSON/Markdown Regulatory Rule Corpus** in Git.
- **Speech/Translation:** **BHASHINI API** primary (for `hi, gu, en, mr, bn, ta`), with **mandatory Text-Only Mode** + manual transcript editor if BHASHINI rate-limits or times out.
- **Demo-Day Reliability Rule:** Never rely solely on a sleeping free cloud container or external speech API during live judging—keep a local FastAPI fallback and pre-validated text/audio test cases ready.
