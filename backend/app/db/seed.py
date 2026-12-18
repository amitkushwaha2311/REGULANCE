"""Idempotent database initialization and regulatory corpus seeding."""

from datetime import date, datetime

from sqlalchemy.orm import Session

from backend.app.corpus.loader import load_corpus
from backend.app.db.models import (
    Base,
    ProductCategory,
    RegulatoryProvision,
    RegulatorySource,
    RequiredDocument,
    Rule,
    RuleVersion,
)

CORE_RULES = [
    ("ELIG-01", "SRC-01:SCH1_CENTRAL", "Special Category Central License", "SPECIAL", 5, "2011-08-05", None, "CENTRAL"),
    ("ELIG-02", "SRC-02:TURNOVER_TIERS", "Turnover > 50 Cr Central License", "TURNOVER", 6, "2026-04-01", None, "CENTRAL"),
    ("ELIG-03", "SRC-01:SCH1_CENTRAL", "Capacity > 2 MT/day Central / UQ-01", "CONFLICT", 4, "2011-08-05", None, "ESCALATE_UQ01"),
    ("ELIG-04", "SRC-02:TURNOVER_TIERS", "Turnover > 1.5 Cr to 50 Cr State", "TURNOVER", 6, "2026-04-01", None, "STATE"),
    ("ELIG-05", "SRC-03:MFG_CAP", "Capacity 101 kg to 2 MT/day State", "CAPACITY", 6, "2026-04-01", None, "STATE"),
    ("ELIG-06", "SRC-02:TURNOVER_TIERS", "Turnover <= 1.5 Cr & Cap <= 100 kg Basic", "TURNOVER", 6, "2026-04-01", None, "BASIC"),
    ("ELIG-07", "SRC-08:NUTRA", "Nutraceutical / NSF Out-of-Scope", "SPECIAL", 3, "2018-01-01", None, "ESCALATE_OOS"),
]


def init_db_and_seed(engine, db: Session) -> None:
    """Create all 18 tables and seed authoritative regulatory corpus idempotently."""
    Base.metadata.create_all(bind=engine)
    corpus = load_corpus()
    rv_data = corpus["rule_version"]

    if not db.get(RuleVersion, rv_data["rule_version_id"]):
        db.add(
            RuleVersion(
                rule_version_id=rv_data["rule_version_id"],
                rule_engine_version=rv_data["rule_engine_version"],
                product_category_version=rv_data["product_category_version"],
                effective_as_of=date.fromisoformat(rv_data["effective_as_of"]),
                changelog=rv_data["changelog"],
            )
        )

    for s in corpus["sources"]:
        if not db.get(RegulatorySource, s["source_id"]):
            db.add(
                RegulatorySource(
                    source_id=s["source_id"],
                    source_version_id=s["source_version_id"],
                    title=s["title"],
                    doc_number=s.get("doc_number"),
                    pub_date=date.fromisoformat(s["pub_date"]) if s.get("pub_date") else None,
                    effective_date=date.fromisoformat(s["effective_date"]),
                    url=s["url"],
                    sha256_hash=s["sha256_hash"],
                    verification_timestamp=datetime.fromisoformat(s["verification_timestamp"]),
                    verification_status=s["verification_status"],
                    superseded_status=s["superseded_status"],
                )
            )
    db.flush()

    for s in corpus["sources"]:
        for p in s.get("provisions", []):
            if not db.get(RegulatoryProvision, p["provision_id"]):
                db.add(
                    RegulatoryProvision(
                        provision_id=p["provision_id"],
                        source_id=s["source_id"],
                        source_version_id=s["source_version_id"],
                        section_ref=p["section_ref"],
                        text_summary=p["text_summary"],
                        last_verified=date.fromisoformat(p["last_verified"]),
                    )
                )

    db.flush()

    for cat in corpus["product_categories"]:
        if not db.get(ProductCategory, cat["category_code"]):
            db.add(ProductCategory(**cat))

    for doc in corpus["required_documents"]:
        if not db.get(RequiredDocument, doc["doc_id"]):
            db.add(RequiredDocument(**doc))

    for rid, pid, name, cat, prio, eff_from, eff_to, effect in CORE_RULES:
        if not db.get(Rule, rid):
            db.add(
                Rule(
                    rule_id=rid,
                    rule_version_id=rv_data["rule_version_id"],
                    provision_id=pid,
                    individual_rule_version="1.0.0",
                    name=name,
                    category=cat,
                    priority=prio,
                    effective_from=date.fromisoformat(eff_from),
                    effective_to=date.fromisoformat(eff_to) if eff_to else None,
                    decision_effect=effect,
                )
            )

    db.commit()
