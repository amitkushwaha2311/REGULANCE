# API_CONTRACT.md — REGULENS (Phase 3.1 Reconciled)

**Date:** 17 December 2026  
**Base Path:** `/api/v1` | **DB ID Mapping:** `business_id == BusinessProfile.profile_id`, `evaluation_id == Decision.decision_id`.  
**Error Envelope:** `{"error_code": "STRING", "message": "STRING", "details": {...}}` (`400`, `404`, `413`, `422`, `429`, `503`).  
**Boundary:** No endpoint submits a real government application or claims official approval.

---

## 1. Endpoint Summary

| Group | Method & Path | Purpose | Auth / Idempotency |
| :--- | :--- | :--- | :--- |
| **Business** | `POST /api/v1/businesses` | Create MSME profile | Session token |
| **Business** | `GET /api/v1/businesses/{business_id}` | Fetch profile + facts | Session token |
| **Business** | `PATCH /api/v1/businesses/{business_id}` | Update profile metadata | Session token |
| **Facts** | `POST /api/v1/businesses/{business_id}/facts` | Extract/submit draft facts | Session token |
| **Facts** | `POST /api/v1/facts/{fact_id}/confirm` | Confirm fact (`user_confirmed=true`) | Idempotent |
| **Facts** | `POST /api/v1/facts/{fact_id}/correct` | Correct fact & confirm | Session token |
| **Language** | `POST /api/v1/language/transcribe` | Audio → transcript (+ fallback flag) | Session token |
| **Language** | `POST /api/v1/language/translate` | Translate + preserve FSSAI terms | Session token |
| **Language** | `POST /api/v1/language/synthesize` | Text → TTS audio (optional) | Session token |
| **Regulatory** | `POST /api/v1/evaluations` | Run deterministic rule engine | Session token |
| **Regulatory** | `GET /api/v1/evaluations/{evaluation_id}` | Reproduce historical decision | Idempotent |
| **Regulatory** | `GET /api/v1/rules` & `GET /api/v1/sources` | List versioned rules & sources | Public read |
| **Documents** | `POST /api/v1/documents` | Upload/declare doc readiness | Session token |
| **Documents** | `GET /api/v1/documents/checklist/{business_id}` | Get 5-state document checklist | Session token |
| **Escalation** | `POST /api/v1/escalations` & `GET /api/v1/escalations/{escalation_id}` | Create/fetch escalation brief | Session token |

---

## 2. Nine Required JSON Examples

### 1. Business Creation (`POST /api/v1/businesses` → `201`)
```json
{"business_name": "Annapurna Crunch", "primary_activity": "packaged_snacks_manufacturing", "operating_states": ["MH"], "preferred_lang": "hi"}
```
**Response:** `{"business_id": "prof_001", "created_at": "2026-12-17T15:00:00+05:30"}`

### 2. Fact Extraction (`POST /api/v1/businesses/prof_001/facts` → `201`)
```json
{"interaction_id": "int_101", "facts": [{"fact_key": "daily_capacity_kg", "value": 250, "unit": "kg/day", "confidence": 0.91}]}
```
**Response:** `{"facts": [{"fact_id": "fact_cap_250", "fact_key": "daily_capacity_kg", "value": 250, "unit": "kg/day", "user_confirmed": false}]}`

### 3. Fact Confirmation (`POST /api/v1/facts/fact_cap_250/confirm` → `200`)
```json
{"confirmed": true}
```
**Response:** `{"fact_id": "fact_cap_250", "user_confirmed": true, "confirmed_at": "2026-12-17T15:01:00+05:30"}`

### 4. Regulatory Evaluation (`POST /api/v1/evaluations` → `200`)
```json
{"evaluation_id": "eval_901", "rule_version_id": "rv_2026_12_17", "pathway_tier": "STATE", "status": "APPLICABLE", "evidence": [{"evidence_id": "ev_01", "source_id": "SRC-03", "source_version_id": "2026.1", "effective_date": "2026-04-01", "provision_ref": "FoSCoS Mfg > 100 kg/day"}], "clarifications": [], "escalation": null}
```

### 5. Unresolved Evaluation — UQ-01 Conflict (`POST /api/v1/evaluations` → `200`)
```json
{"evaluation_id": "eval_902", "rule_version_id": "rv_2026_12_17", "pathway_tier": "ESCALATE", "status": "UNRESOLVED", "evidence": [{"source_id": "SRC-01", "provision_ref": "Schedule 1 > 2 MT/day", "is_conflict_flag": true}, {"source_id": "SRC-02", "provision_ref": "Turnover <= 1.5 Cr (2026-04-01)", "is_conflict_flag": true}], "escalation": {"escalation_id": "esc_301", "trigger_type": "CONFLICT"}}
```

### 6. Document Checklist (`GET /api/v1/documents/checklist/prof_001` → `200`)
```json
{"business_id": "prof_001", "readiness_state": "INCOMPLETE", "checklist": [{"doc_id": "DOC-06", "requirement_applicability": "APPLICABLE", "upload_presence": "NOT_UPLOADED", "validity_status": "UNVERIFIED", "checklist_state": "MISSING", "provision_ref": "SRC-03:FormB_Blueprint"}, {"doc_id": "DOC-12", "requirement_applicability": "INAPPLICABLE", "upload_presence": "NOT_UPLOADED", "validity_status": "UNVERIFIED", "checklist_state": "INAPPLICABLE", "provision_ref": "SRC-03:PvtLtd_Only"}]}
```

### 7. Document Mismatch (`POST /api/v1/documents` → `201`)
```json
{"doc_record_id": "drec_55", "doc_id": "DOC-07", "requirement_applicability": "APPLICABLE", "upload_presence": "UPLOADED", "validity_status": "MISMATCHED", "checklist_state": "UNRESOLVED", "warnings": ["Machinery list total (600 kg/day) exceeds confirmed daily_capacity_kg (250 kg/day)."]}
```

### 8. Escalation Creation (`POST /api/v1/escalations` → `201`)
```json
{"escalation_id": "esc_302", "trigger_type": "OUT_OF_SCOPE", "summary": "Ashwagandha + blood-sugar claim triggers Nutraceutical/NSF rules.", "recommended_authority": "FSSAI Central Licensing Authority / Regulatory Specialist"}
```

### 9. API Validation Error (`422 Unprocessable Entity`)
```json
{"error_code": "VALIDATION_ERROR", "message": "Invalid language code.", "details": {"field": "lang", "allowed": ["hi", "gu", "en", "mr", "bn", "ta"]}}
```
