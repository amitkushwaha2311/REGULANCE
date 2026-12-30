# REGULENS — Phase 14 End-to-End Demo Guide

**Date:** 2026-12-30

## 1. Problem, Users & Architecture

- **Problem:** Indian MSMEs (packaged-snacks manufacturers) face complex FSSAI Registration/Licensing rules across multiple Indian languages, leading to misclassified applications, missing documents, or unverified consultant advice.
- **Solution Architecture:** FastAPI + SQLite (`backend/app/main.py`) with:
  1. 6-language intake & AI4Bharat-compatible provider adapters (`backend/app/language/`),
  2. Explicit fact confirmation/correction (`user_confirmed=True`),
  3. Deterministic P1–P6 FSSAI rule engine & SHA-256 verified corpus (`backend/app/engine/`, `backend/app/corpus/`),
  4. Evidence-backed Decision Pack & JSON/PDF export (`backend/app/services/decision_pack_service.py`),
  5. Mock Form A/B preparation, 5-status document checklist, and non-bypassable escalation workflow.

## 2. Implemented vs. Simulated

- **Implemented & Verified:** Business onboarding, 6-language text intake, deterministic unit normalization, explicit confirmation/correction, P1–P6 FSSAI evaluation, `UQ-01` fail-closed escalation, Decision Pack persistence & SHA-256 verification, Unicode PDF & JSON export, 5-status document checklist, structured mock Form A/B, and immutable audit trail.
- **Simulated / Unavailable Without External Endpoints:** Live AI4Bharat ASR/NMT/TTS inference (simulated via `httpx.MockTransport` / local `ThreadingHTTPServer`; returns honest fallback in ₹0 offline mode) and FoSCoS filing (mock non-official draft only; never submits to government portals).

## 3. Reproducible Demo Command

Run the automated synthetic demo walkthrough:

```bash
python -m pytest tests/test_phase14_evaluation_demo.py -v
```
