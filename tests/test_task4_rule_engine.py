"""Task 4 tests: deterministic rule engine T-01..T-10 boundary, conflict, and safety cases."""

from copy import deepcopy
from datetime import date

from backend.app.corpus.loader import load_corpus
from backend.app.engine.rule_engine import evaluate_rules

EVAL_DATE = date(2026, 12, 17)


def _sources() -> dict:
    return {s["source_id"]: s for s in load_corpus()["sources"]}


def _base_facts(**overrides):
    base = {
        "annual_turnover_inr": 4_000_000,
        "daily_capacity_kg": 60,
        "entity_type": "PROPRIETORSHIP",
        "multi_state_operations": False,
        "import_export": False,
    }
    base.update(overrides)
    return base


def test_t01_missing_turnover() -> None:
    res = evaluate_rules(_base_facts(annual_turnover_inr=None), _sources(), EVAL_DATE)
    assert res.status == "UNRESOLVED"
    assert res.pathway_tier == "NEEDS_CLARIFICATION"
    assert res.clarifications[0]["missing_fact_key"] == "annual_turnover_inr"


def test_t02_missing_capacity() -> None:
    res = evaluate_rules(_base_facts(annual_turnover_inr=22_000_000, daily_capacity_kg=None), _sources(), EVAL_DATE)
    assert res.status == "UNRESOLVED"
    assert res.pathway_tier == "NEEDS_CLARIFICATION"
    assert res.clarifications[0]["missing_fact_key"] == "daily_capacity_kg"


def test_t03_exactly_2mt_per_day() -> None:
    res = evaluate_rules(_base_facts(annual_turnover_inr=100_000_000, daily_capacity_kg=2000), _sources(), EVAL_DATE)
    assert res.status == "APPLICABLE"
    assert res.pathway_tier == "STATE"


def test_t04_above_2mt_low_turnover_uq01_conflict() -> None:
    res = evaluate_rules(_base_facts(annual_turnover_inr=12_000_000, daily_capacity_kg=2500), _sources(), EVAL_DATE)
    assert res.status == "UNRESOLVED"
    assert res.pathway_tier == "ESCALATE"
    assert res.escalation["trigger_type"] == "CONFLICT"
    assert {e.source_id for e in res.evidence_specs} == {"SRC-01", "SRC-02"}


def test_t05_below_2mt_low_turnover_capacity_override() -> None:
    res = evaluate_rules(_base_facts(annual_turnover_inr=4_000_000, daily_capacity_kg=1500), _sources(), EVAL_DATE)
    assert res.status == "APPLICABLE"
    assert res.pathway_tier == "STATE"


def test_t06_turnover_boundaries() -> None:
    s = _sources()
    assert evaluate_rules(_base_facts(annual_turnover_inr=15_000_000, daily_capacity_kg=80), s, EVAL_DATE).pathway_tier == "BASIC"
    assert evaluate_rules(_base_facts(annual_turnover_inr=15_000_001, daily_capacity_kg=80), s, EVAL_DATE).pathway_tier == "STATE"
    assert evaluate_rules(_base_facts(annual_turnover_inr=500_000_000, daily_capacity_kg=80), s, EVAL_DATE).pathway_tier == "STATE"
    assert evaluate_rules(_base_facts(annual_turnover_inr=500_000_001, daily_capacity_kg=80), s, EVAL_DATE).pathway_tier == "CENTRAL"


def test_t07_importer_vs_marketplace_seller() -> None:
    s = _sources()
    imp = evaluate_rules(_base_facts(import_export=True), s, EVAL_DATE)
    assert imp.pathway_tier == "CENTRAL"
    seller = evaluate_rules(_base_facts(marketplace_seller=True), s, EVAL_DATE)
    assert seller.pathway_tier == "BASIC"


def test_t08_installed_vs_actual_crosses_2mt_uq01() -> None:
    res = evaluate_rules(
        _base_facts(annual_turnover_inr=50_000_000, daily_capacity_kg=2500, installed_capacity_kg_day=2500, actual_production_kg_day=500),
        _sources(),
        EVAL_DATE,
    )
    assert res.status == "UNRESOLVED"
    assert res.pathway_tier == "ESCALATE"


def test_t09_future_2027_rule_isolated() -> None:
    res = evaluate_rules(_base_facts(), _sources(), EVAL_DATE)
    assert any("2027-07-01" in adv for adv in res.future_advisories)
    assert any("SUPERSEDED" in note for note in res.superseded_notes)


def test_t10_stale_or_tampered_source_fails_closed() -> None:
    tampered = deepcopy(_sources())
    tampered["SRC-02"]["sha256_hash"] = "0" * 64
    res = evaluate_rules(_base_facts(), tampered, EVAL_DATE)
    assert res.status == "UNRESOLVED"
    assert res.pathway_tier == "ESCALATE"
