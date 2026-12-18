# COMPONENT_SPECIFICATION.md — REGULENS (Phase 3.1 Reconciled)

**Date:** 17 December 2026  
**Scope:** Full contract specification for all 14 modular layers.

---

| # | Module | Input | Validation | Processing | Output | Error States | Dependencies | Persistence | Evidence / Provenance |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | **User Interaction** *(Separate)* | User voice/text, files | Client-side MIME/size hint | Renders 6-lang UI & disclaimers | `/api/v1/*` JSON | Network timeout | API Layer | None | Displays citations |
| **2** | **Voice & Language** | Audio (≤10MB) / UTF-8 text + `lang` | `lang IN {hi,gu,en,mr,bn,ta}` | BHASHINI ASR/NMT/TTS + text fallback | `LanguageInteraction` | `413`, `429`, `503` (falls back to text) | None (leaf adapter) | Writes `LanguageInteraction` | Preserves raw utterance |
| **3** | **Fact Extraction** | `translated_en` + `profile_id` | Valid `fact_key` & numeric unit parse | LLM/regex draft extraction | Draft `BusinessFact[]` (`confirmed=false`) | `422` ambiguous unit | Language Service | Writes `BusinessFact` | Links `interaction_id` |
| **4** | **Fact Confirmation** | `fact_id`, `CONFIRM`/`CORRECT` | Must belong to `profile_id` | Sets `user_confirmed=true` | Confirmed `BusinessFact` | `404`, `409` | Fact Extraction | Writes `UserConfirmation` | Immutable edit log |
| **5** | **Regulatory Source Repo** | `source_id`, `eval_date` | SHA-256 hash check | Filters `ACTIVE` / `FUTURE` / `SUPERSEDED` | `RegulatorySource[]` | `500` hash mismatch (fail closed) | Database | Reads `RegulatorySource` | Hash-verified texts |
| **6** | **Deterministic Rule Engine** | Confirmed `BusinessFact[]` + `RuleVersion` | All required facts `confirmed=true` | P1–P6 evaluation (`UQ-01` safe) | `Decision` + `Clarification[]` | `UNRESOLVED` (fail closed) | Source Repo, Evidence | Writes `Decision`, `Clarification` | Snapshots `fact_snapshot_json` |
| **7** | **Evidence & Provenance** | `Decision`, `Rule[]`, `Source[]` | Non-empty `source_id` & `effective_date` | Binds decision to law & hash | `Evidence[]` | `500` missing citation | Source Repo | Writes `Evidence` | Guarantees reproducibility |
| **8** | **Document Readiness** | `Decision`, `BusinessFact[]`, `DocumentRecord[]` | 5MB max, magic-byte MIME | Computes 5-state `checklist_state` | `RequiredDocument[]` | `413`, `415`, `MISMATCHED` | Rule Engine, Evidence | Writes `DocumentRecord` | Links `provision_id` |
| **9** | **Mock Application Prep** | `Decision`, `DocumentRecord[]` | Requires `READY_FOR_USER_REVIEW` | Maps Form A/B JSON + disclaimer | Mock Package or `BLOCKED` | `409` incomplete/blocked | Rule Engine, Doc Engine, Evidence | Reads `Decision` | Attaches non-official banner |
| **10** | **Human Escalation** | `Decision` (`CONFLICT`/`OOS`) | Valid `trigger_type` | Builds authority/FSM brief | `Escalation` | `400` | Rule Engine, Evidence | Writes `Escalation` | Preserves conflicting sources |
| **11** | **Audit & Logging** | Mutation events | PII masking check | Appends immutable event | `audit_event_id` | `500` (fail closed on audit err) | Database | Append-only `AuditEvent` | Full audit trail |
| **12** | **API / Backend Layer** | HTTP requests | Pydantic v2 + `X-Session-ID` | Routes to services (zero rule logic) | `/api/v1/*` JSON | `400/404/413/422/429/503` | Modules 2–11, 14 | Session routing | Standard error envelope |
| **13** | **Database & Storage** | SQLAlchemy queries | FK & `RESTRICT` constraints | ACID persistence | Entities | `500` | None | SQLite / Postgres | Immutable history |
| **14** | **Security & Privacy** | Raw payloads & uploads | Magic bytes, PII regex, prompt-injection strip | Sanitizes untrusted doc text | Clean payloads | `403`, `413`, `429` | None | Logs security events | Protects secrets & PII |
