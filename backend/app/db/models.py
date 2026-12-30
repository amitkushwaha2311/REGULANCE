"""All 18 SQLAlchemy 2.0 entities matching DATABASE_SCHEMA.md (Phase 3.1 Reconciled)."""

from datetime import UTC, date, datetime
from uuid import uuid4

from sqlalchemy import (
    JSON,
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def utc_now() -> datetime:
    return datetime.now(UTC)


def new_uuid() -> str:
    return str(uuid4())


class Base(DeclarativeBase):
    """Declarative base for all 18 REGULENS entities."""


class BusinessProfile(Base):
    __tablename__ = "business_profiles"

    profile_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    business_name: Mapped[str] = mapped_column(Text, nullable=False)
    entity_type: Mapped[str | None] = mapped_column(String(32), nullable=True)
    operating_states: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    primary_activity: Mapped[str] = mapped_column(Text, nullable=False)
    preferred_lang: Mapped[str] = mapped_column(String(8), nullable=False, default="en")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now)

    __table_args__ = (Index("idx_business_created_at", "created_at"),)


class LanguageInteraction(Base):
    __tablename__ = "language_interactions"

    interaction_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    profile_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("business_profiles.profile_id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False
    )
    original_lang: Mapped[str] = mapped_column(String(8), nullable=False)
    raw_audio_ref: Mapped[str | None] = mapped_column(Text, nullable=True)
    raw_transcript: Mapped[str] = mapped_column(Text, nullable=False)
    translated_en: Mapped[str] = mapped_column(Text, nullable=False)
    asr_confidence: Mapped[float] = mapped_column(Float, nullable=False)
    fallback_used: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)

    __table_args__ = (Index("idx_lang_profile_created", "profile_id", "created_at"),)


class BusinessFact(Base):
    __tablename__ = "business_facts"

    fact_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    profile_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("business_profiles.profile_id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False
    )
    interaction_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("language_interactions.interaction_id", ondelete="SET NULL", onupdate="CASCADE"), nullable=True
    )
    fact_key: Mapped[str] = mapped_column(String(64), nullable=False)
    value_json: Mapped[object] = mapped_column(JSON, nullable=False)
    unit: Mapped[str | None] = mapped_column(String(32), nullable=True)
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)
    user_confirmed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now)

    __table_args__ = (Index("idx_fact_profile_key_active", "profile_id", "fact_key", "is_active"),)


class UserConfirmation(Base):
    __tablename__ = "user_confirmations"

    confirmation_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    fact_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("business_facts.fact_id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False
    )
    profile_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("business_profiles.profile_id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False
    )
    action: Mapped[str] = mapped_column(String(16), nullable=False)  # CONFIRM | CORRECT | REJECT
    previous_value: Mapped[object | None] = mapped_column(JSON, nullable=True)
    confirmed_value: Mapped[object] = mapped_column(JSON, nullable=False)
    confirmed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)

    __table_args__ = (Index("idx_conf_fact_id", "fact_id"),)


class RegulatorySource(Base):
    __tablename__ = "regulatory_sources"

    source_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    source_version_id: Mapped[str] = mapped_column(String(64), nullable=False)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    doc_number: Mapped[str | None] = mapped_column(Text, nullable=True)
    pub_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    effective_date: Mapped[date] = mapped_column(Date, nullable=False)
    url: Mapped[str] = mapped_column(Text, nullable=False)
    sha256_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    verification_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    verification_status: Mapped[str] = mapped_column(String(20), nullable=False)  # VERIFIED | PROVISIONAL | UNRESOLVED
    superseded_status: Mapped[str] = mapped_column(String(20), nullable=False)  # ACTIVE | FUTURE | SUPERSEDED
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now)

    __table_args__ = (UniqueConstraint("source_id", "source_version_id", name="uq_source_version"),)


class RegulatoryProvision(Base):
    __tablename__ = "regulatory_provisions"

    provision_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    source_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("regulatory_sources.source_id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False
    )
    source_version_id: Mapped[str] = mapped_column(String(64), nullable=False)
    section_ref: Mapped[str] = mapped_column(Text, nullable=False)
    text_summary: Mapped[str] = mapped_column(Text, nullable=False)
    last_verified: Mapped[date] = mapped_column(Date, nullable=False)

    __table_args__ = (UniqueConstraint("source_id", "source_version_id", "section_ref", name="uq_provision_ref"),)


class RuleVersion(Base):
    __tablename__ = "rule_versions"

    rule_version_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    rule_engine_version: Mapped[str] = mapped_column(String(32), nullable=False)
    product_category_version: Mapped[str] = mapped_column(String(32), nullable=False)
    effective_as_of: Mapped[date] = mapped_column(Date, nullable=False)
    changelog: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)


class Rule(Base):
    __tablename__ = "rules"

    rule_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    rule_version_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("rule_versions.rule_version_id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False
    )
    provision_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("regulatory_provisions.provision_id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False
    )
    individual_rule_version: Mapped[str] = mapped_column(String(32), nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(20), nullable=False)
    priority: Mapped[int] = mapped_column(Integer, nullable=False)
    effective_from: Mapped[date] = mapped_column(Date, nullable=False)
    effective_to: Mapped[date | None] = mapped_column(Date, nullable=True)
    decision_effect: Mapped[str] = mapped_column(Text, nullable=False)

    __table_args__ = (Index("idx_rule_version_priority", "rule_version_id", "priority"),)


class RuleCondition(Base):
    __tablename__ = "rule_conditions"

    condition_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    rule_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("rules.rule_id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False
    )
    fact_key: Mapped[str] = mapped_column(String(64), nullable=False)
    operator: Mapped[str] = mapped_column(String(16), nullable=False)
    threshold_json: Mapped[object] = mapped_column(JSON, nullable=False)
    unit: Mapped[str | None] = mapped_column(String(32), nullable=True)

    __table_args__ = (Index("idx_rule_cond_rule_id", "rule_id"),)


class RuleException(Base):
    __tablename__ = "rule_exceptions"

    exception_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    rule_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("rules.rule_id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False
    )
    provision_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("regulatory_provisions.provision_id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False
    )
    condition_expr: Mapped[dict] = mapped_column(JSON, nullable=False)
    override_effect: Mapped[str] = mapped_column(Text, nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)

    __table_args__ = (Index("idx_rule_exc_rule_id", "rule_id"),)


class ProductCategory(Base):
    __tablename__ = "product_categories"

    category_code: Mapped[str] = mapped_column(String(32), primary_key=True)
    source_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("regulatory_sources.source_id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False
    )
    category_version: Mapped[str] = mapped_column(String(32), nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    additive_ref: Mapped[str | None] = mapped_column(Text, nullable=True)
    allergen_triggers: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    is_special_category: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    __table_args__ = (UniqueConstraint("category_code", "category_version", name="uq_cat_version"),)


class RequiredDocument(Base):
    __tablename__ = "required_documents"

    doc_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    provision_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("regulatory_provisions.provision_id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(Text, nullable=False)
    trigger_expr: Mapped[dict] = mapped_column(JSON, nullable=False)
    is_conditional: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    clarification_prompt: Mapped[str | None] = mapped_column(Text, nullable=True)

    __table_args__ = (Index("idx_req_doc_provision", "provision_id"),)


class DocumentRecord(Base):
    __tablename__ = "document_records"

    doc_record_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    profile_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("business_profiles.profile_id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False
    )
    doc_id: Mapped[str] = mapped_column(
        String(32), ForeignKey("required_documents.doc_id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False
    )
    requirement_applicability: Mapped[str] = mapped_column(String(20), nullable=False)
    upload_presence: Mapped[str] = mapped_column(String(20), nullable=False)
    validity_status: Mapped[str] = mapped_column(String(20), nullable=False)
    checklist_state: Mapped[str] = mapped_column(String(20), nullable=False)
    file_name: Mapped[str | None] = mapped_column(Text, nullable=True)
    mime_type: Mapped[str | None] = mapped_column(String(128), nullable=True)
    size_bytes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    extracted_meta: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    extraction_confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now)

    __table_args__ = (UniqueConstraint("profile_id", "doc_id", name="uq_profile_doc"),)


class Decision(Base):
    __tablename__ = "decisions"

    decision_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    profile_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("business_profiles.profile_id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False
    )
    rule_version_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("rule_versions.rule_version_id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False
    )
    pathway_tier: Mapped[str] = mapped_column(String(32), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    rule_engine_version: Mapped[str] = mapped_column(String(32), nullable=False)
    effective_date_context: Mapped[date] = mapped_column(Date, nullable=False)
    fact_snapshot_json: Mapped[dict] = mapped_column(JSON, nullable=False)
    normalized_facts_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    source_versions_json: Mapped[dict] = mapped_column(JSON, nullable=False)
    individual_rule_versions_json: Mapped[dict] = mapped_column(JSON, nullable=False)
    evaluated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)

    __table_args__ = (Index("idx_decision_profile_eval", "profile_id", "evaluated_at"),)


class Evidence(Base):
    __tablename__ = "evidence"

    evidence_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    decision_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("decisions.decision_id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False
    )
    rule_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("rules.rule_id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False
    )
    source_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("regulatory_sources.source_id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False
    )
    provision_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("regulatory_provisions.provision_id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False
    )
    source_version_id: Mapped[str] = mapped_column(String(64), nullable=False)
    sha256_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    effective_date: Mapped[date] = mapped_column(Date, nullable=False)
    verification_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    verification_status: Mapped[str] = mapped_column(String(20), nullable=False)
    superseded_status: Mapped[str] = mapped_column(String(20), nullable=False)
    supporting_fact_ids: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    is_conflict_flag: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now)

    __table_args__ = (
        Index("idx_evidence_decision_id", "decision_id"),
        Index("idx_evidence_source_id", "source_id"),
    )


class Clarification(Base):
    __tablename__ = "clarifications"

    clarification_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    profile_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("business_profiles.profile_id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False
    )
    decision_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("decisions.decision_id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False
    )
    missing_fact_key: Mapped[str] = mapped_column(String(64), nullable=False)
    question_by_lang: Mapped[dict] = mapped_column(JSON, nullable=False)
    resolved: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)

    __table_args__ = (Index("idx_clarif_profile_resolved", "profile_id", "resolved"),)


class Escalation(Base):
    __tablename__ = "escalations"

    escalation_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    profile_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("business_profiles.profile_id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False
    )
    decision_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("decisions.decision_id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False
    )
    trigger_type: Mapped[str] = mapped_column(String(32), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="OPEN")  # OPEN | UNDER_REVIEW | RESOLVED | CLOSED
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    conflicting_source_ids: Mapped[list[str] | None] = mapped_column(JSON, nullable=True)
    recommended_authority: Mapped[str] = mapped_column(Text, nullable=False)
    assigned_reviewer: Mapped[str | None] = mapped_column(String(128), nullable=True)
    resolution_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    resolution_evidence: Mapped[list[str] | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (Index("idx_esc_profile_decision", "profile_id", "decision_id"),)


class AuditEvent(Base):
    __tablename__ = "audit_events"

    audit_event_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    profile_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("business_profiles.profile_id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False
    )
    event_type: Mapped[str] = mapped_column(String(64), nullable=False)
    actor: Mapped[str] = mapped_column(String(64), nullable=False)
    payload_masked: Mapped[dict] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)


class DecisionPack(Base):
    __tablename__ = "decision_packs"

    pack_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    profile_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("business_profiles.profile_id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False
    )
    decision_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("decisions.decision_id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False
    )
    pack_version: Mapped[str] = mapped_column(String(16), nullable=False, default="1.0.0")
    normalized_facts_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    pack_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    pack_json: Mapped[dict] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)

    __table_args__ = (
        Index("idx_decision_pack_profile_created", "profile_id", "created_at"),
        Index("idx_decision_pack_decision_id", "decision_id"),
    )
