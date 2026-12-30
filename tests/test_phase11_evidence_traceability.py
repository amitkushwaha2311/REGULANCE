"""Phase 11 tests: Regulatory source registry, rule-to-evidence traceability, UQ-01 conflicts, and Decision Pack consistency."""

from copy import deepcopy
from datetime import date
import json

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from backend.app.corpus.loader import compute_source_hash, filter_sources_by_date, load_corpus
from backend.app.db.seed import init_db_and_seed
from backend.app.db.session import create_db_engine, get_db
from backend.app.engine.rule_engine import evaluate_rules
from backend.app.main import create_app
from tests.test_phase8_4_decision_pack_export import _extract_pdf_unicode_text

EVAL_DATE = date(2026, 12, 17)


@pytest.fixture()
def env(tmp_path):
    eng = create_db_engine(f"sqlite:///{tmp_path / 'phase11_test.db'}")
    TestSession = sessionmaker(bind=eng, autoflush=False, autocommit=False, expire_on_commit=False)
    with TestSession() as db:
        init_db_and_seed(eng, db)

    app = create_app()

    def override_db():
        with TestSession() as db:
            yield db

    app.dependency_overrides[get_db] = override_db
    with TestClient(app) as client:
        yield client
    eng.dispose()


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


def _create_and_confirm(client: TestClient, *, turnover: float, capacity: float, import_export: bool = False, multi_state: bool = False) -> str:
    bid = client.post(
        "/api/v1/businesses",
        json={
            "business_name": "Traceability Snacks",
            "operating_states": ["MH"],
            "preferred_lang": "en",
            "entity_type": "PROPRIETORSHIP",
        },
    ).json()["business_id"]
    facts = client.post(
        f"/api/v1/businesses/{bid}/facts",
        json={
            "facts": [
                {"fact_key": "annual_turnover_inr", "value": turnover, "unit": "INR"},
                {"fact_key": "daily_capacity_kg", "value": capacity, "unit": "kg/day"},
                {"fact_key": "entity_type", "value": "PROPRIETORSHIP"},
                {"fact_key": "multi_state_operations", "value": multi_state},
                {"fact_key": "import_export", "value": import_export},
            ]
        },
    ).json()["facts"]
    for f in facts:
        assert client.post(f"/api/v1/facts/{f['fact_id']}/confirm", json={"confirmed": True}).status_code == 200
    return bid


def test_source_registry_distinguishes_active_future_superseded() -> None:
    """Corpus distinguishes ACTIVE, FUTURE (SRC-06), and SUPERSEDED (SRC-01-LEGACY-12L) without fabricating missing IDs."""
    corpus = load_corpus()
    by_id = {s["source_id"]: s for s in corpus["sources"]}
    assert "SRC-01-LEGACY-12L" in by_id
    assert by_id["SRC-01-LEGACY-12L"]["superseded_status"] == "SUPERSEDED"
    assert by_id["SRC-06"]["superseded_status"] == "FUTURE"
    assert by_id["SRC-06"]["effective_date"] == "2027-07-01"

    active, future, superseded = filter_sources_by_date(corpus["sources"], EVAL_DATE)
    assert {s["source_id"] for s in future} == {"SRC-06"}
    assert {s["source_id"] for s in superseded} == {"SRC-01-LEGACY-12L"}
    assert all(s["verification_status"] == "VERIFIED" for s in active)


def test_missing_unverified_and_future_sources_fail_closed() -> None:
    """Missing, unverified, or pre-effective sources fail closed with ESCALATE / UNRESOLVED."""
    sources_missing = deepcopy(_sources())
    sources_missing.pop("SRC-02")
    res_missing = evaluate_rules(_base_facts(), sources_missing, EVAL_DATE)
    assert res_missing.pathway_tier == "ESCALATE"
    assert res_missing.status == "UNRESOLVED"

    sources_unverified = deepcopy(_sources())
    sources_unverified["SRC-03"]["verification_status"] = "UNVERIFIED"
    sources_unverified["SRC-03"]["sha256_hash"] = compute_source_hash(sources_unverified["SRC-03"])
    res_unverified = evaluate_rules(_base_facts(), sources_unverified, EVAL_DATE)
    assert res_unverified.pathway_tier == "ESCALATE"
    assert res_unverified.status == "UNRESOLVED"

    res_pre = evaluate_rules(_base_facts(), _sources(), date(2026, 3, 31))
    assert res_pre.pathway_tier == "ESCALATE"
    assert res_pre.status == "UNRESOLVED"


@pytest.mark.parametrize(
    ("facts_override", "expected_tier", "expected_rule_ids", "expected_sources"),
    [
        ({}, "BASIC", {"ELIG-06"}, {"SRC-02"}),
        ({"annual_turnover_inr": 22_000_000, "daily_capacity_kg": 400}, "STATE", {"ELIG-04", "ELIG-05"}, {"SRC-02", "SRC-03"}),
        ({"annual_turnover_inr": 600_000_000, "daily_capacity_kg": 500}, "CENTRAL", {"ELIG-02"}, {"SRC-02"}),
        ({"import_export": True}, "CENTRAL", {"ELIG-01"}, {"SRC-01"}),
    ],
)
def test_rule_to_source_traceability_across_tiers(facts_override, expected_tier, expected_rule_ids, expected_sources) -> None:
    res = evaluate_rules(_base_facts(**facts_override), _sources(), EVAL_DATE)
    assert res.pathway_tier == expected_tier
    assert res.status == "APPLICABLE"
    assert {e.rule_id for e in res.evidence_specs} == expected_rule_ids
    assert {e.source_id for e in res.evidence_specs} == expected_sources


def test_uq01_conflict_and_decision_pack_json_pdf_evidence_consistency(env: TestClient) -> None:
    """UQ-01 produces conflicting evidence in Decision Pack and identical citations in JSON and PDF exports."""
    bid = _create_and_confirm(env, turnover=12_000_000, capacity=2500)
    ev = env.post("/api/v1/evaluations", json={"business_id": bid, "eval_date": "2026-12-17"}).json()
    assert ev["pathway_tier"] == "ESCALATE"
    assert ev["status"] == "UNRESOLVED"

    pack = env.post("/api/v1/decision-packs", json={"business_id": bid}).json()
    assert len(pack["evidence_references"]) == 2
    assert all(e["is_conflict_flag"] is True for e in pack["evidence_references"])
    assert {e["source_id"] for e in pack["evidence_references"]} == {"SRC-01", "SRC-02"}
    assert all(c["resolution_status"] == "UNRESOLVED" for c in pack["conflicts"])

    r_json = env.get(f"/api/v1/decision-packs/{pack['pack_id']}/export/json", params={"business_id": bid})
    r_pdf = env.get(f"/api/v1/decision-packs/{pack['pack_id']}/export/pdf", params={"business_id": bid})
    assert r_json.status_code == 200
    assert r_pdf.status_code == 200
    exported = json.loads(r_json.content.decode("utf-8"))
    assert exported["evidence_references"] == pack["evidence_references"]

    pdf_text = _extract_pdf_unicode_text(r_pdf.content)
    for ev_ref in pack["evidence_references"]:
        assert ev_ref["provision_id"] in pdf_text
        assert ev_ref["source_version_id"] in pdf_text
        assert ev_ref["sha256_hash"] in pdf_text
