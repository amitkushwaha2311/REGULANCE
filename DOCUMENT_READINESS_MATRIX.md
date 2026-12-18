# DOCUMENT_READINESS_MATRIX.md — REGULENS (Phase 2)

**Research Date:** 17 December 2026  
**Sources:** `SRC-01`, `SRC-03` (FoSCoS Form A & Form B Annexure 2 Checklists)  
**Rule:** Never mark every Annexure 2 document as mandatory for every manufacturer. Classify strictly as `APPLICABLE`, `CONDITIONAL`, `INAPPLICABLE`, `MISSING`, or `UNRESOLVED`.

---

## 1. Document Readiness Matrix (Packaged Snacks Manufacturing)

| Doc ID | Document Name | Form A (Basic) | Form B (State/Central Mfg) | Triggering Business Fact | Official Provision | Classification Logic & Clarification Prompt |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **DOC-01** | **Form A / Form B (Signed)** | `APPLICABLE` | `APPLICABLE` | `pathway_tier` | `SRC-01`, `SRC-03` | Mandatory for all applications. Ask: *"Is the authorized signatory available to sign?"* |
| **DOC-02** | **Photo ID & Passport Photo of Applicant/Signatory** | `APPLICABLE` | `APPLICABLE` | `all_applicants` | `SRC-03` | Mandatory (Aadhaar/PAN/Voter ID/Passport). If unconfirmed → `MISSING`. |
| **DOC-03** | **Premises Possession Proof (Sale Deed / Registered Rent Agreement + Utility Bill)** | `APPLICABLE` | `APPLICABLE` | `premises_tenure` | `SRC-03` | Mandatory. If residential flat without commercial permission → flag `UNRESOLVED / BLOCKED` (Scenario 4). |
| **DOC-04** | **Food Category List (Cat 15.1 / 15.2)** | `APPLICABLE` | `APPLICABLE` | `product_categories` | `SRC-03`, `SRC-04` | Mandatory. Must list exact snack items. |
| **DOC-05** | **Schedule 4 Hygiene Declaration** | `APPLICABLE` | `CONDITIONAL` (integrated in FSMS) | `pathway_tier = BASIC` | `SRC-01` | Mandatory for Form A; superseded by full FSMS plan for Form B. |
| **DOC-06** | **Processing Unit Layout / Blueprint (sq.m dimensions & zoning)** | `INAPPLICABLE` | `APPLICABLE` | `pathway_tier IN {STATE, CENTRAL}` AND `activity = mfg` | `SRC-03` | Mandatory for Form B manufacturers; `INAPPLICABLE` for Form A. Ask: *"Do you have a dimensioned floor plan?"* |
| **DOC-07** | **List of Equipment & Machinery (Number, Capacity, HP)** | `INAPPLICABLE` | `APPLICABLE` | `pathway_tier IN {STATE, CENTRAL}` AND `activity = mfg` | `SRC-03` | Mandatory for Form B manufacturers. Must reconcile with `installed_capacity_kg_day`. |
| **DOC-08** | **Water Potability Test Report (Chemical & Bacteriological)** | `INAPPLICABLE` | `APPLICABLE` (if water used in processing/washing) | `pathway_tier IN {STATE, CENTRAL}` AND `uses_water = true` | `SRC-03`, `SRC-01` Sch 4 | Mandatory from NABL/recognized lab. If `uses_water` unknown → ask; if missing → `MISSING / BLOCKED`. |
| **DOC-09** | **Authority Letter / Board Resolution (Nomination of Responsible Person)** | `INAPPLICABLE` | `CONDITIONAL` | `entity_type IN {PARTNERSHIP, PVT_LTD, LLP, COOP}` (or Proprietor nominating manager) | `SRC-03` | `INAPPLICABLE` for sole proprietor acting alone; `APPLICABLE` for Partnership/Company. |
| **DOC-10** | **Proprietorship Declaration / Affidavit** | `INAPPLICABLE` | `CONDITIONAL` | `entity_type = PROPRIETORSHIP` | `SRC-03` | `APPLICABLE` only for Proprietorship Form B; `INAPPLICABLE` otherwise. |
| **DOC-11** | **Registered Partnership Deed** | `INAPPLICABLE` | `CONDITIONAL` | `entity_type = PARTNERSHIP` | `SRC-03` | `APPLICABLE` only for Partnership; `INAPPLICABLE` for Proprietorship/Pvt Ltd. |
| **DOC-12** | **Certificate of Incorporation + MoA & AoA** | `INAPPLICABLE` | `CONDITIONAL` | `entity_type IN {PVT_LTD, PUBLIC_LTD, LLP}` | `SRC-03` | `APPLICABLE` only for incorporated entities. |
| **DOC-13** | **Import Export Code (IEC) + Import Docs** | `INAPPLICABLE` | `CONDITIONAL` | `import_export = true` | `SRC-01` Sch 1, `SRC-03` | `APPLICABLE` only if importing/exporting (triggers Central License). |
| **DOC-14** | **NOC from Municipality / Local Body / PCB** | `INAPPLICABLE` | `CONDITIONAL` | State/local industrial zoning rules | `SRC-03` | `CONDITIONAL` / `UNRESOLVED` if local municipal rules require trade/PCB NOC. |
