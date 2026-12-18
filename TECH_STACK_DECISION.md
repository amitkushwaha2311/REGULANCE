# TECH_STACK_DECISION.md — REGULENS (Phase 3)

**Date:** 17 December 2026  
**Constraints:** ₹0 monetary budget priority; NO local GPU; must remain functional in text-only mode.

---

## 1. Finalized Stack & Zero-Budget Evaluation

| Layer | Selected Technology | Why Selected | Limitations & Constraints | License / Terms | Alternatives | ₹0 Feasibility |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Frontend (Separate Workstream)** | **React / Next.js (Static Export)** on **Cloudflare Pages** | Fast static delivery; avoids Vercel Hobby's non-commercial restriction | No SSR Node server on free static Pages (API calls go to FastAPI) | MIT (React/Next); Cloudflare Free Terms | Vercel Hobby (personal/non-commercial only), GitHub Pages | **₹0** |
| **Backend** | **Python 3.11+ / FastAPI / Pydantic v2** | Strict schema validation, OpenAPI auto-docs, deterministic Python rule engine | Single-process unless scaled | MIT | Flask, Django | **₹0** |
| **Backend Hosting** | **Render Free Web Service** + **Local Demo Fallback** | Easy GitHub deploy, 750 free hrs/mo, no credit card | **15-min inactivity sleep (30–60s cold start)**; **ephemeral disk** | Render Free Terms | Hugging Face Spaces (2 vCPU, 16GB RAM, ephemeral disk) | **₹0** |
| **Database** | **SQLite** (local/MVP) with SQLAlchemy/SQLModel | Zero config, ACID, built into Python | Ephemeral on Render restarts unless backed up or paired with Neon/Supabase Postgres Free | Public Domain | PostgreSQL (Neon/Supabase Free tier if multi-instance persistence needed) | **₹0** |
| **Document Processing** | **PyMuPDF (`fitz`)** / `pypdf` + `python-docx` | Fast CPU-only text extraction from PDFs/DOCX | Scanned image PDFs without text layer require manual review or lightweight OCR fallback | AGPL (`PyMuPDF`) / BSD (`pypdf`) / MIT (`python-docx`) | `pdfplumber`; Tesseract OCR (CPU-only fallback) | **₹0** |
| **Language (ASR/NMT/TTS)** | **BHASHINI API** + **Mandatory Text-Only Fallback** | Covers all 6 target languages (`hi, gu, en, mr, bn, ta`) with zero local GPU | PoC/non-commercial free tier; strict rate limits (`429`); requires registration | BHASHINI PoC Terms | IndicTrans2 / Whisper `tiny`/`base` (MIT, slow on 2-vCPU without GPU) | **₹0** |
| **Testing** | **Pytest** + `httpx` TestClient | Automated rule-engine regression, API contract, and 30-utterance tests | None | MIT | `unittest` | **₹0** |

---

## 2. Architecture Decision Records (ADRs)

- **ADR-01 (Deterministic Rule Engine over LLM Decisions):** Eligibility and checklist classification MUST be executed in pure Python over confirmed `BusinessFact` records; LLMs are restricted to NLU extraction and localized explanations. *Reason:* Guarantees 100% reproducibility and auditability.
- **ADR-02 (Cloudflare Pages over Vercel Hobby):** Static frontend hosting uses Cloudflare Pages because Vercel Hobby prohibits commercial/business use.
- **ADR-03 (SQLite for MVP with Postgres Migration Path):** SQLite via SQLAlchemy ORM enables zero-setup local & single-container execution, with clean migration to PostgreSQL if persistent cloud hosting is required later.
- **ADR-04 (Text-Only First Resilience):** Speech is an input/output enhancement; every endpoint and workflow must operate 100% via text + transcript editing if BHASHINI is rate-limited or unreachable.
- **ADR-05 (PyMuPDF License Awareness):** Note that `PyMuPDF` is AGPL-3.0; if commercial distribution without AGPL obligations is desired later, swap to `pypdf` (BSD) + `pdfplumber` (MIT).
