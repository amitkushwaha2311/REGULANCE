# REGULENS — Phase 12 Mock Application Report

**Date:** 2026-12-30  
**Endpoint:** `GET /api/v1/businesses/{business_id}/mock-application`

- Generates a structured non-official draft application strictly from confirmed `BusinessFact` rows (`build_structured_mock_application`).
- Distinguishes `FORM_A` (`BASIC`) and `FORM_B` (`STATE`/`CENTRAL`) **only** when `Decision.status == "APPLICABLE"`, linked regulatory `Evidence` exists, and no open escalation blocks progression.
- Separately surfaces `missing_facts`, `uncertain_facts`, `unconfirmed_fact_keys`, `conflicts`, `clarifications`, `evidence_references`, and `is_official_foscos_submission: false` with `NON_OFFICIAL_DISCLAIMER`.
