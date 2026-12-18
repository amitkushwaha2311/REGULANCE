# FORM_A_FORM_B_FIELD_MAPPING.md — REGULENS (Phase 2)

**Research Date:** 17 December 2026  
**Sources:** `SRC-01` (Schedule 2 Form A & Form B), `SRC-03` (FoSCoS Portal Workflows)

---

## 1. Form A Mapping (Basic Registration — Petty Food Business)

| Section / Field | Business Fact Mapped | Mandatory? | Notes / Common Mistakes |
| :--- | :--- | :--- | :--- |
| **Applicant Name & Designation** | `owner_name`, `entity_type` | Yes | Mismatch with Aadhaar/PAN name causes rejection. |
| **Kind of Business (KoB)** | `business_activity` (Petty Manufacturer) | Yes | Selecting "Retailer" instead of "Manufacturer" for home-made snacks. |
| **Premises Address & Pin Code** | `premises_address`, `state` | Yes | Must match utility bill / rent agreement. |
| **Contact Details (Mobile/Email)** | `contact_info` | Yes | Used for FoSCoS OTP; must belong to applicant, not agent. |
| **Food Category / Products** | `product_categories` (e.g., Cat 15.1) | Yes | Using vague "all snacks" text instead of FoSCoS standardized codes. |
| **Installed Capacity / Turnover** | `daily_capacity_kg`, `annual_turnover_inr` | Yes | Exceeding 100 kg/day or ₹1.5 Cr invalidates Form A. |
| **Schedule 4 Declaration** | `hygiene_declaration` | Yes | Self-signed hygiene & sanitation undertaking. |

---

## 2. Form B Mapping (State / Central License — Manufacturing)

| Section / Field | Business Fact Mapped | Mandatory? | Notes / Common Mistakes |
| :--- | :--- | :--- | :--- |
| **Entity & Constitution Details** | `legal_name`, `entity_type`, `cin_or_pan` | Yes | Proprietorship vs. Partnership vs. Pvt Ltd mismatch with constitution proof. |
| **Premises & Jurisdiction** | `premises_address`, `state`, `multi_state` | Yes | Multi-state Head Office requires Central License. |
| **Kind of Business (KoB) — Manufacturing** | `business_activity = manufacturer` | Yes | Must select Manufacturing + exact Food Category (15.1 / 15.2). |
| **Installed Capacity (kg/day or MT/day)** | `installed_capacity_kg_day` | Yes | Must match Equipment & Machinery HP list uploaded in Annexure 2. |
| **Equipment & Machinery Details** | `machinery_list` (name, count, HP, capacity) | Yes | Missing HP or capacity mismatch with Form B triggers deficiency notice. |
| **Water Source & Potability** | `water_source`, `water_test_report_date` | Yes | Missing chemical/bacteriological lab report is #1 Form B rejection reason. |
| **Nominee / Responsible Person** | `nominee_name`, `nominee_id` | Yes | Must be supported by signed Authority Letter (for Partnership/Company). |
| **Food Safety Management System (FSMS)** | `fsms_plan_status` | Yes | Required for manufacturing license compliance. |

---

## 3. Common Application Mistakes & Deficiency Handling
1. **Wrong KoB Selection:** Choosing Retailer/Distributor instead of Manufacturer for packaged snacks.
2. **Capacity-Machinery Mismatch:** Declaring 150 kg/day in Form B while uploaded machinery list totals 500 kg/day.
3. **Unrecognized Lab Water Report:** Uploading a local RO TDS strip instead of a NABL/public health lab chemical + bacteriological report.
4. **Deficiency Notice Response:** FoSCoS gives a fixed response window (typically 30 days **[PROVISIONAL]**) to reply to Designated Officer queries; failure leads to auto-rejection.
5. **Modification & Renewal:** Capacity upgrades crossing 100 kg/day or 2 MT/day require FoSCoS modification *before* production scale-up.
