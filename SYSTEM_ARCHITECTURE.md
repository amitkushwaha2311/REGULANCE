# SYSTEM_ARCHITECTURE.md — REGULENS (Phase 3.1 Reconciled)

**Date:** 17 December 2026  
**Status:** Architecture & Specification Only (No code or frontend implementation)  
**Dependency Rule:** Strictly acyclic, top-down layered architecture. API and UI layers contain zero regulatory decision logic.

---

## 1. High-Level System Architecture

```mermaid
flowchart TB
    subgraph L1["Presentation Layer (Separate Frontend Workstream)"]
        UI["Cloudflare Pages UI (Voice + Text Fallback)"]
    end
    subgraph L2["API & Security Layer"]
        GW["FastAPI v1 Gateway + Auth + Upload/Input Validation"]
    end
    subgraph L3["Language & Fact Services"]
        LANG["Language Service (BHASHINI / Text Fallback)"]
        FACT["Fact Extraction & Explicit Confirmation Gate"]
    end
    subgraph L4["Deterministic Core & Provenance (Zero UI/API Dependencies)"]
        RULE["Deterministic Rule Engine"]
        DOC["Document Readiness Engine"]
        MOCK["Mock Submission & Escalation"]
        EVID["Evidence & Provenance Engine"]
        SRC["Regulatory Source Repo (SHA-256 Verified)"]
    end
    subgraph L5["Persistence & Audit"]
        AUDIT["Immutable Audit Logger"]
        DB["SQLite / Postgres (18 Entities)"]
    end

    UI --> GW
    GW --> LANG
    GW --> FACT
    GW --> RULE
    GW --> DOC
    GW --> MOCK
    FACT --> LANG
    RULE --> SRC
    RULE --> EVID
    DOC --> RULE
    DOC --> EVID
    MOCK --> RULE
    MOCK --> DOC
    MOCK --> EVID
    EVID --> SRC
    GW --> AUDIT
    RULE --> AUDIT
    DOC --> AUDIT
    AUDIT --> DB
    SRC --> DB
```

---

## 2. Validated Acyclic Dependency Direction
1. **Presentation → API Gateway** only (never touches DB or Rule Engine directly).
2. **API Gateway → Services & Core** (orchestrates requests; contains zero business/regulatory logic).
3. **Fact Extraction → Language Service** (one-way: `LanguageInteraction` → draft `BusinessFact`).
4. **Deterministic Core (`Rule`, `Document`, `Mock`) → `Evidence & Provenance` → `Regulatory Source Repo`** (strictly downward; `Rule Engine` never imports `Language`, `API`, or `UI`).
5. **All Decision-Producing Modules → `Audit & Logging` → `Database`** (strictly downward, zero cycles).
