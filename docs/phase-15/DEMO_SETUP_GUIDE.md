# REGULENS — Demo Setup & Execution Guide

## 1. Local Setup (₹0, No GPU Required)
```bash
python -m pip install -e ".[dev]"
```

## 2. Start Backend & Frontend Locally
Terminal 1 (Backend API):
```bash
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```
Terminal 2 (Frontend Static Server):
```bash
python -m http.server 8080 --directory frontend
```
Open `http://127.0.0.1:8080/` (or `http://127.0.0.1:8080/approach.html#regulensNavigator` for the 8-screen workspace; append `?intro=1` to `index.html` to replay the fullscreen logo intro video).

## 3. Reproducible Synthetic Demo Walkthrough
1. Onboard synthetic business (`Demo Synthetic Namkeen Works`, state `GJ`, language `gu`).
2. Submit Gujarati transcript (`મારું ટર્નઓવર 80 લાખ અને રોજની ક્ષમતા 60 કિલો છે`) via `/api/v1/language/intake`.
3. Verify unconfirmed drafts yield `NEEDS_CLARIFICATION`, then explicitly confirm all facts.
4. Run `POST /api/v1/evaluations` -> `BASIC` (`APPLICABLE`) with `SRC-02` provenance.
5. Generate Decision Pack (`POST /api/v1/decision-packs`) and export JSON + Unicode PDF.
6. Inspect `GET /api/v1/businesses/{id}/mock-application` (`FORM_A`, `is_official_foscos_submission: false`) and document checklist.
7. Correct `daily_capacity_kg` to `2500` and re-evaluate -> `ESCALATE` / `UNRESOLVED` (`UQ-01` conflict).

Automated scriptable demo verification:
```bash
python -m pytest tests/test_phase14_evaluation_demo.py -v
```
