"""Service layer bridging DB confirmed facts, corpus sources, deterministic rule engine, and provenance."""

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.db.models import (
    BusinessFact,
    BusinessProfile,
    Clarification,
    Decision,
    Escalation,
    Evidence,
    RegulatorySource,
)
from backend.app.engine.rule_engine import evaluate_rules
from backend.app.services.audit import log_audit_event


def _load_sources_map(db: Session) -> dict[str, dict]:
    rows = db.scalars(select(RegulatorySource)).all()
    return {
        r.source_id: {
            "source_id": r.source_id,
            "source_version_id": r.source_version_id,
            "title": r.title,
            "effective_date": r.effective_date.isoformat(),
            "sha256_hash": r.sha256_hash,
            "verification_timestamp": r.verification_timestamp,
            "verification_status": r.verification_status,
            "superseded_status": r.superseded_status,
            "provisions": [],  # hash check uses DB source_version_id/effective_date; full hash verified at load_corpus
        }
        for r in rows
    }


def run_evaluation(db: Session, *, profile: BusinessProfile, eval_date: date | None = None) -> Decision:
    """Evaluate confirmed BusinessFacts for a BusinessProfile and persist Decision + Evidence."""
    from backend.app.corpus.loader import load_corpus

    effective_eval_date = eval_date or date.fromisoformat(settings.eval_date_default)
    corpus = load_corpus()
    sources_map = {s["source_id"]: s for s in corpus["sources"]}

    # Sync verification_status from DB if overridden in tests (e.g. stale source test)
    db_sources = {r.source_id: r for r in db.scalars(select(RegulatorySource)).all()}
    for sid, db_src in db_sources.items():
        if sid in sources_map:
            sources_map[sid]["verification_status"] = db_src.verification_status
            sources_map[sid]["sha256_hash"] = db_src.sha256_hash

    confirmed_rows = db.scalars(
        select(BusinessFact).where(
            BusinessFact.profile_id == profile.profile_id,
            BusinessFact.is_active.is_(True),
            BusinessFact.user_confirmed.is_(True),
        )
    ).all()

    facts_dict = {r.fact_key: r.value_json for r in confirmed_rows}
    fact_id_by_key = {r.fact_key: r.fact_id for r in confirmed_rows}

    result = evaluate_rules(facts_dict, sources_map, effective_eval_date)
    rv = corpus["rule_version"]

    decision = Decision(
        profile_id=profile.profile_id,
        rule_version_id=rv["rule_version_id"],
        pathway_tier=result.pathway_tier,
        status=result.status,
        rule_engine_version=rv["rule_engine_version"],
        effective_date_context=effective_eval_date,
        fact_snapshot_json=result.normalized_facts,
        normalized_facts_hash=result.normalized_facts_hash,
        source_versions_json={s["source_id"]: s["source_version_id"] for s in corpus["sources"]},
        individual_rule_versions_json={e.rule_id: "1.0.0" for e in result.evidence_specs},
    )
    db.add(decision)
    db.flush()

    for spec in result.evidence_specs:
        src = sources_map[spec.source_id]
        db_src = db_sources[spec.source_id]
        db.add(
            Evidence(
                decision_id=decision.decision_id,
                rule_id=spec.rule_id,
                source_id=spec.source_id,
                provision_id=spec.provision_id,
                source_version_id=src["source_version_id"],
                sha256_hash=db_src.sha256_hash,
                effective_date=date.fromisoformat(src["effective_date"]),
                verification_timestamp=db_src.verification_timestamp,
                verification_status=db_src.verification_status,
                superseded_status=db_src.superseded_status,
                supporting_fact_ids=[fact_id_by_key[k] for k in spec.supporting_fact_keys if k in fact_id_by_key],
                is_conflict_flag=spec.is_conflict_flag,
            )
        )

    for clar in result.clarifications:
        db.add(
            Clarification(
                profile_id=profile.profile_id,
                decision_id=decision.decision_id,
                missing_fact_key=clar["missing_fact_key"],
                question_by_lang=clar["question_by_lang"],
            )
        )

    if result.escalation:
        db.add(
            Escalation(
                profile_id=profile.profile_id,
                decision_id=decision.decision_id,
                trigger_type=result.escalation["trigger_type"],
                summary=result.escalation["summary"],
                conflicting_source_ids=result.escalation.get("conflicting_source_ids"),
                recommended_authority=result.escalation["recommended_authority"],
            )
        )

    log_audit_event(
        db,
        profile_id=profile.profile_id,
        event_type="EVALUATION_COMPLETED",
        actor="rule_engine",
        payload={
            "decision_id": decision.decision_id,
            "pathway_tier": decision.pathway_tier,
            "status": decision.status,
            "facts_hash": decision.normalized_facts_hash,
        },
    )
    db.commit()
    return decision
