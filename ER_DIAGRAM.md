# ER_DIAGRAM.md — REGULENS (Phase 3.1 Reconciled)

**Date:** 17 December 2026  
**Scope:** 1:1 Entity-Relationship Diagram matching all 18 entities and foreign keys in [DATABASE_SCHEMA.md](file:///c:/Users/AMIT%20KUSHWAHA/OneDrive/Desktop/REGULENCE/DATABASE_SCHEMA.md).

```mermaid
erDiagram
    BusinessProfile ||--o{ LanguageInteraction : "receives"
    BusinessProfile ||--o{ BusinessFact : "has"
    LanguageInteraction ||--o{ BusinessFact : "yields"
    BusinessFact ||--o{ UserConfirmation : "verified_by"
    BusinessProfile ||--o{ UserConfirmation : "confirms"
    BusinessProfile ||--o{ DocumentRecord : "submits"
    RequiredDocument ||--o{ DocumentRecord : "tracks"
    RegulatoryProvision ||--o{ RequiredDocument : "mandates"

    RegulatorySource ||--o{ RegulatoryProvision : "contains"
    RegulatorySource ||--o{ ProductCategory : "defines"
    RuleVersion ||--o{ Rule : "snapshots"
    RegulatoryProvision ||--o{ Rule : "grounds"
    Rule ||--o{ RuleCondition : "requires"
    Rule ||--o{ RuleException : "overridden_by"

    BusinessProfile ||--o{ Decision : "evaluated_for"
    RuleVersion ||--o{ Decision : "uses"
    Decision ||--o{ Evidence : "proven_by"
    Rule ||--o{ Evidence : "cited_in"
    RegulatorySource ||--o{ Evidence : "sourced_from"
    RegulatoryProvision ||--o{ Evidence : "supports"

    BusinessProfile ||--o{ Clarification : "asked"
    Decision ||--o{ Clarification : "requests"
    BusinessProfile ||--o{ Escalation : "escalated_for"
    Decision ||--o{ Escalation : "triggers"
    BusinessProfile ||--o{ AuditEvent : "logs"
```
