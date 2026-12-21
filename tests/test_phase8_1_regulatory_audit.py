"""Phase 8.1 regression tests: effective-date gating, verification status, P3 NSF evidence, and /rules as_of_date filtering."""

from copy import deepcopy
from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from backend.app.corpus.loader import compute_source_hash, load_corpus
from backend.app.db.seed import init_db_and_seed
from backend.app.db.session import create_db_engine, get_db
from backend.app.engine.rule_engine import evaluate_rules
from backend.app.main import create_app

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


@pytest.fixture()
def client(tmp_path):
    eng = create_db_engine(f"sqlite:///{tmp_path / 'phase8_1_test.db'}")
    TestSession = sessionmaker(bind=eng, autoflush=False, autocommit=False, expire_on_commit=False)
    with TestSession() as db:
        init_db_and_seed(eng, db)

    app = create_app()

    def override_db():
        with TestSession() as db:
            yield db

    app.dependency_overrides[get_db] = override_db
    with TestClient(app) as c:
        yield c
    eng.dispose()


def test_pre_effective_eval_date_fails_closed() -> None:
    """Evaluating before SRC-02/SRC-03 effective_date (2026-04-01) must fail closed, not apply future rules."""
    pre_effective = date(2026, 3, 31)
    res = evaluate_rules(_base_facts(), _sources(), pre_effective)
    assert res.status == "UNRESOLVED"
    assert res.pathway_tier == "ESCALATE"
    assert res.escalation is not None
    assert res.escalation["trigger_type"] == "CONFLICT"
    assert "SRC-02" in res.escalation["conflicting_source_ids"]


def test_exact_effective_date_boundary_succeeds() -> None:
    """Evaluating on exact effective_date (2026-04-01) must pass P2 and resolve BASIC."""
    res = evaluate_rules(_base_facts(), _sources(), date(2026, 4, 1))
    assert res.status == "APPLICABLE"
    assert res.pathway_tier == "BASIC"


def test_non_verified_source_status_fails_closed() -> None:
    """Any verification_status other than VERIFIED (e.g., STALE, PROVISIONAL) must fail closed."""
    for bad_status in ("STALE", "PROVISIONAL", "UNVERIFIED", "UNRESOLVED"):
        sources = deepcopy(_sources())
        sources["SRC-01"]["verification_status"] = bad_status
        sources["SRC-01"]["sha256_hash"] = compute_source_hash(sources["SRC-01"])
        res = evaluate_rules(_base_facts(), sources, EVAL_DATE)
        assert res.status == "UNRESOLVED"
        assert res.pathway_tier == "ESCALATE"
        assert res.escalation is not None
        assert res.escalation["trigger_type"] == "CONFLICT"


def test_superseded_or_future_active_source_fails_closed() -> None:
    """Required active sources marked SUPERSEDED or FUTURE must fail closed."""
    for bad_superseded in ("SUPERSEDED", "FUTURE"):
        sources = deepcopy(_sources())
        sources["SRC-02"]["superseded_status"] = bad_superseded
        sources["SRC-02"]["sha256_hash"] = compute_source_hash(sources["SRC-02"])
        res = evaluate_rules(_base_facts(), sources, EVAL_DATE)
        assert res.status == "UNRESOLVED"
        assert res.pathway_tier == "ESCALATE"
        assert res.escalation is not None
        assert "SRC-02" in res.escalation["conflicting_source_ids"]


def test_missing_src09_fails_closed() -> None:
    """SRC-09 is part of P2 integrity gating and must fail closed if missing."""
    sources = deepcopy(_sources())
    sources.pop("SRC-09")
    res = evaluate_rules(_base_facts(), sources, EVAL_DATE)
    assert res.status == "UNRESOLVED"
    assert res.pathway_tier == "ESCALATE"
    assert res.escalation is not None
    assert "SRC-09" in res.escalation["conflicting_source_ids"]


def test_p3_non_specified_ingredient_attaches_src09_evidence() -> None:
    """uses_non_specified_ingredient=True must attach SRC-09:NSF evidence."""
    res = evaluate_rules(_base_facts(uses_non_specified_ingredient=True), _sources(), EVAL_DATE)
    assert res.status == "UNRESOLVED"
    assert res.pathway_tier == "ESCALATE"
    assert res.escalation is not None
    assert res.escalation["trigger_type"] == "OUT_OF_SCOPE"
    assert [(e.source_id, e.provision_id) for e in res.evidence_specs] == [("SRC-09", "SRC-09:NSF")]


def test_p3_both_nutra_and_nsf_attaches_both_evidences() -> None:
    """Both nutraceutical claim and non-specified ingredient must attach both SRC-08 and SRC-09 evidence."""
    res = evaluate_rules(
        _base_facts(has_nutraceutical_or_therapeutic_claim=True, uses_non_specified_ingredient=True),
        _sources(),
        EVAL_DATE,
    )
    assert res.status == "UNRESOLVED"
    assert res.pathway_tier == "ESCALATE"
    assert {(e.source_id, e.provision_id) for e in res.evidence_specs} == {
        ("SRC-08", "SRC-08:NUTRA"),
        ("SRC-09", "SRC-09:NSF"),
    }


def test_entity_type_affects_constitution_docs_not_tier(client: TestClient) -> None:
    """entity_type must not alter licensing tier, while driving entity-specific constitution documents."""
    prop_res = evaluate_rules(_base_facts(entity_type="PROPRIETORSHIP"), _sources(), EVAL_DATE)
    pvt_res = evaluate_rules(_base_facts(entity_type="PVT_LTD"), _sources(), EVAL_DATE)
    assert prop_res.pathway_tier == "BASIC"
    assert pvt_res.pathway_tier == "BASIC"

    def _create_state_and_get_docs(entity_type: str) -> dict[str, dict]:
        bid = client.post(
            "/api/v1/businesses",
            json={
                "business_name": f"Test {entity_type}",
                "entity_type": entity_type,
                "operating_states": ["MH"],
                "primary_activity": "packaged_snacks_manufacturing",
                "preferred_lang": "en",
            },
        ).json()["business_id"]
        facts = client.post(
            f"/api/v1/businesses/{bid}/facts",
            json={
                "facts": [
                    {"fact_key": "annual_turnover_inr", "value": 22_000_000, "unit": "INR"},
                    {"fact_key": "daily_capacity_kg", "value": 400, "unit": "kg/day"},
                    {"fact_key": "entity_type", "value": entity_type},
                    {"fact_key": "multi_state_operations", "value": False},
                    {"fact_key": "import_export", "value": False},
                ]
            },
        ).json()["facts"]
        for f in facts:
            rc = client.post(f"/api/v1/facts/{f['fact_id']}/confirm", json={"confirmed": True})
            assert rc.status_code == 200
        ev = client.post("/api/v1/evaluations", json={"business_id": bid, "eval_date": "2026-12-17"})
        assert ev.json()["pathway_tier"] == "STATE"
        r_docs = client.get(f"/api/v1/documents/checklist/{bid}")
        assert r_docs.status_code == 200
        docs = r_docs.json()["checklist"]
        return {d["doc_id"]: d for d in docs}

    prop_docs = _create_state_and_get_docs("PROPRIETORSHIP")
    pvt_docs = _create_state_and_get_docs("PVT_LTD")
    assert prop_docs["DOC-12"]["requirement_applicability"] == "INAPPLICABLE"
    assert pvt_docs["DOC-12"]["requirement_applicability"] == "APPLICABLE"


def test_uq01_non_bypassable_with_high_capacity_low_turnover() -> None:
    """UQ-01 conflict remains non-bypassable and fails closed regardless of entity_type."""
    for et in ("PROPRIETORSHIP", "PARTNERSHIP", "LLP", "PVT_LTD"):
        res = evaluate_rules(
            _base_facts(annual_turnover_inr=12_000_000, daily_capacity_kg=2500, entity_type=et),
            _sources(),
            EVAL_DATE,
        )
        assert res.status == "UNRESOLVED"
        assert res.pathway_tier == "ESCALATE"
        assert res.escalation is not None
        assert res.escalation["trigger_type"] == "CONFLICT"


def test_rules_endpoint_filters_by_as_of_date(client: TestClient) -> None:
    """GET /api/v1/rules?as_of_date=... must filter rules by effective_from/effective_to."""
    r_all = client.get("/api/v1/rules")
    assert r_all.status_code == 200
    all_rules = r_all.json()["rules"]
    assert len(all_rules) > 0

    r_pre = client.get("/api/v1/rules", params={"as_of_date": "2026-01-01"})
    assert r_pre.status_code == 200
    pre_rules = r_pre.json()["rules"]
    assert len(pre_rules) < len(all_rules)
    for rule in pre_rules:
        assert rule["effective_from"] <= "2026-01-01"

    r_active = client.get("/api/v1/rules", params={"as_of_date": "2026-12-17"})
    assert r_active.status_code == 200
    active_ids = {r["rule_id"] for r in r_active.json()["rules"]}
    assert "ELIG-02" in active_ids
    assert "ELIG-03" in active_ids
