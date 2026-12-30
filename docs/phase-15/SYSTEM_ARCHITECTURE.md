# REGULENS — System Architecture

```mermaid
flowchart LR
    U["MSME User (6 Languages: hi, gu, en, mr, bn, ta)"] --> FE["Frontend (Studio Namma-Inspired UI + 8-Screen Navigator)"]
    FE --> API["FastAPI Backend (/api/v1/*)"]
    API --> LANG["AI4Bharat-Compatible Adapters (ASR / NMT / TTS + Honest Fallback)"]
    LANG --> EXT["Deterministic Unit & Fact Extractor (Drafts: user_confirmed=false)"]
    EXT --> CONF["Explicit User Confirmation / Correction"]
    CONF --> ENG["Deterministic FSSAI Rule Engine (P1-P6 Precedence, UQ-01 Fail-Closed)"]
    CORP["SHA-256 Verified Corpus (sources_2026.json)"] --> ENG
    ENG --> DP["Decision Pack Service (JSON + Unicode PDF Export)"]
    ENG --> DOC["5-Status Document Checklist & Mock Form A/B"]
    ENG --> ESC["Escalation Workflow (OPEN -> UNDER_REVIEW -> RESOLVED/CLOSED)"]
    API --> DB["SQLite / SQLAlchemy (19 Entities + AuditEvents + FK Enforcement)"]
```

## Core Architectural Boundaries
- **Deterministic Authority:** Only `backend/app/engine/rule_engine.py` determines FSSAI pathway tiers (`BASIC`, `STATE`, `CENTRAL`, `NEEDS_CLARIFICATION`, `ESCALATE`).
- **Confirmation Gate:** `run_evaluation()` and `build_structured_mock_application()` consume only `BusinessFact` rows with `is_active=True` and `user_confirmed=True`.
- **Non-Official Mock Boundary:** REGULENS never submits applications to FoSCoS or claims FSSAI approval.
