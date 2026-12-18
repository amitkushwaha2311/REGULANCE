# EVIDENCE_PROVENANCE_ARCHITECTURE.md — REGULENS (Phase 3.1 Reconciled)

**Date:** 17 December 2026  
**Purpose:** Ensure every regulatory conclusion is provable, dated, hash-verified, and historically reproducible.

---

## 1. Evidence Ownership & Reconciled Provenance Schema
- **Ownership:** `Decision` owns `Evidence` rows (`Evidence.decision_id → Decision.decision_id`), while `RegulatorySource` and `RegulatoryProvision` are immutable reference entities (`ON DELETE RESTRICT`).
- **Regulatory-Source Evidence vs. Uploaded Business Documents:**
  - *Regulatory-Source Evidence (`Evidence` + `RegulatorySource`):* Authoritative legal texts (Gazettes, FoSCoS tables) proving *why* a rule applies.
  - *Uploaded Business Documents (`DocumentRecord`):* Untrusted user-supplied proofs (water report, blueprint) evaluated for readiness—never treated as legal rules.
- **Reconciled Fields on `Evidence`:** `evidence_id`, `decision_id`, `rule_id`, `source_id`, `source_version_id`, `provision_id`, `sha256_hash`, `effective_date`, `verification_timestamp`, `verification_status`, `superseded_status`, `supporting_fact_ids`, `is_conflict_flag`, `created_at`, `updated_at`.

---

## 2. Hash Generation, Verification & Source Changes
1. **Hash Methodology:** On ingestion into `/sources/`, the canonical UTF-8 text/PDF bytes of each `RegulatorySource` are hashed using **SHA-256** (`sha256_hash`). At startup and before evaluation, the `Regulatory Source Repository` verifies the file's current SHA-256 against `RegulatorySource.sha256_hash` (failing closed if tampered).
2. **When Source Content Changes:** A new `source_version_id` and `RuleVersion` row are created; the previous version is marked `superseded_status = SUPERSEDED` (`effective_to` set), never overwritten.
3. **Retiring & Future Rules:**
   - *Outdated (`SUPERSEDED`):* Pre-`2026-04-01` ₹12L rule is retired (`status=SUPERSEDED`) and excluded from active evaluation.
   - *Future-Effective (`FUTURE`):* `SRC-06` (`2027-07-01`) is stored with `superseded_status=FUTURE` and excluded when `effective_date_context < 2027-07-01`.
4. **Historical Reproduction vs. Current Re-Evaluation:**
   - **Reproducing Historical Decision:** `GET /api/v1/evaluations/{evaluation_id}` loads `fact_snapshot_json`, `normalized_facts_hash` (SHA-256 of canonical sorted JSON), `rule_version_id`, `rule_engine_version`, `product_category_version`, `effective_date_context`, `source_versions_json`, and `individual_rule_versions_json`—producing the exact original result even after newer rules are published.
   - **Re-Evaluating Under Current Rules:** `POST /api/v1/evaluations` creates a *new* `Decision` using the latest `RuleVersion` and current `effective_date_context` without mutating historical `Decision` rows.
