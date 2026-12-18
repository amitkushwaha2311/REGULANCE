# REGULATORY_ENGINE_SPECIFICATION.md — REGULENS (Phase 2)

**Research Date:** 17 December 2026  
**Scope:** Evidence-First Regulatory Knowledge Model & Deterministic Engine Specification (Design only — NO code implementation).

---

## 1. Core Domain Entities (Data Model)

| Entity | Purpose | Key Attributes |
| :--- | :--- | :--- |
| **`BusinessProfile`** | Canonical MSME record per session | `profile_id`, `business_name`, `entity_type`, `operating_states[]`, `primary_activity`, `created_at` |
| **`BusinessFact`** | Individual extracted & confirmed fact | `fact_id`, `profile_id`, `fact_key`, `value`, `unit`, `original_utterance`, `raw_transcript`, `source_lang`, `confidence`, `user_confirmed: bool` |
| **`RegulatorySource`** | Authoritative legal/portal document | `source_id`, `title`, `doc_number`, `pub_date`, `effective_date`, `version`, `url`, `status (ACTIVE|FUTURE|SUPERSEDED)` |
| **`RegulatoryProvision`** | Specific clause/section within a source | `provision_id`, `source_id`, `section_ref`, `text_summary`, `last_verified` |
| **`Rule`** | Deterministic evaluation rule | `rule_id`, `rule_version_id`, `target_outcome`, `priority`, `provision_ids[]` |
| **`RuleCondition`** | Boolean predicate over `BusinessFact` | `condition_id`, `rule_id`, `fact_key`, `operator`, `threshold_value`, `unit` |
| **`RuleException`** | Override or exclusion condition | `exception_id`, `rule_id`, `override_outcome`, `reason`, `provision_id` |
| **`ProductCategory`** | FSSAI Food Category System mapping | `category_code (15.1|15.2)`, `name`, `standard_type`, `additive_ref`, `allergen_triggers[]` |
| **`RequiredDocument`** | Checklist item with readiness logic | `doc_id`, `name`, `trigger_conditions[]`, `provision_id`, `status (APPLICABLE|CONDITIONAL|INAPPLICABLE|MISSING|UNRESOLVED)` |
| **`Decision`** | Deterministic engine output | `decision_id`, `profile_id`, `pathway_tier`, `status (APPLICABLE|CONDITIONAL|INAPPLICABLE|UNRESOLVED)`, `rule_version_id`, `timestamp` |
| **`Evidence`** | Immutable link from Decision to Law | `evidence_id`, `decision_id`, `rule_id`, `provision_id`, `effective_date`, `confirmed_fact_ids[]` |
| **`Clarification`** | Targeted question for missing/ambiguous fact | `clarification_id`, `fact_key`, `question_text_by_lang{}`, `reason`, `resolved: bool` |
| **`Escalation`** | Fail-closed handoff brief | `escalation_id`, `trigger_type (CONFLICT|NON_COMPLIANT|OUT_OF_SCOPE|LOW_CONFIDENCE)`, `summary`, `recommended_authority` |
| **`RuleVersion`** | Snapshot of active rule corpus | `rule_version_id`, `effective_as_of_date`, `changelog`, `approved_by` |

---

## 2. Four Decision Statuses
1. **`APPLICABLE`**: All required facts confirmed; rule conditions met with active, non-conflicting evidence.
2. **`CONDITIONAL`**: Pathway or document applies only if a stated condition holds (explicitly surfaced to user).
3. **`INAPPLICABLE`**: Confirmed facts establish that a rule/document does not apply (e.g., Form A layout blueprint, or Pvt Ltd MoA for a Proprietorship).
4. **`UNRESOLVED`**: Missing required facts, conflicting official sources, future-effective ambiguity, or specialized out-of-scope triggers. **Missing information is NEVER silently treated as `false`.**

---

## 3. Fail-Closed Behaviour & LLM Boundary
- **LLM Role (Strict Boundary):** LLMs may assist with multilingual NLU extraction and plain-language vernacular explanations, **but must NEVER independently decide eligibility or invent citations**.
- **5 Fail-Closed Rules:**
  1. Missing required evidence/fact → emit `Clarification` + `UNRESOLVED`.
  2. Two active official sources conflict (e.g., Schedule 1 > 2 MT/day vs. turnover-only reading) → record conflict + emit `Escalation`.
  3. Unclear/specialized rule (e.g., Nutraceutical/NSF) → emit `Escalation`.
  4. Outdated/superseded source (e.g., pre-April 2026 ₹12L limit) → flag as `SUPERSEDED`, exclude from active evaluation.
  5. Future effective date (e.g., `SRC-06` effective `2027-07-01`) → **do NOT apply prematurely** as of `2026-12-17`; surface only as an upcoming advisory.
