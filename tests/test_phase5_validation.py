"""Phase 5 Comprehensive Validation: UQ-01 adversarial, provenance, security, and API edge cases."""

from copy import deepcopy
from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from backend.app.corpus.loader import load_corpus
from backend.app.db.models import RegulatorySource
from backend.app.db.seed import init_db_and_seed
from backend.app.db.session import create_db_engine, get_db
from backend.app.engine.rule_engine import evaluate_rules
from backend.app.main import create_app


@pytest.fixture()
def env(tmp_path):
    eng = create_db_engine(f"sqlite:///{tmp_path / 'p5_test.db'}")
    TestSession = sessionmaker(bind=eng, autoflush=False, autocommit=False, expire_on_commit=False)
    with TestSession() as db:
        init_db_and_seed(eng, db)
    app = create_app()

    def override_db():
        with TestSession() as db:
            yield db

    app.dependency_overrides[get_db] = override_db
    with TestClient(app) as client:
        yield client, TestSession
    eng.dispose()


def _seed_confirmed_business(client: TestClient, facts: dict, name: str = "Test Mfg") -> str:
    bid = client.post(
        "/api/v1/businesses",
        json={"business_name": name, "operating_states": ["MH"], "preferred_lang": "en"},
    ).json()["business_id"]
    r = client.post(
        f"/api/v1/businesses/{bid}/facts",
        json={"facts": [{"fact_key": k, "value": v} for k, v in facts.items()]},
    )
    for f in r.json()["facts"]:
        client.post(f"/api/v1/facts/{f['fact_id']}/confirm", json={"confirmed": True})
    return bid


# --- UQ-01 Adversarial Tests (All 10 Vectors) ---

def test_uq01_cannot_be_bypassed_by_special_category_importer_or_eou() -> None:
    sources = {s["source_id"]: s for s in load_corpus()["sources"]}
    facts = {
        "annual_turnover_inr": 10_000_000,  # <= 50 Cr
        "daily_capacity_kg": 2500,          # > 2 MT/day -> UQ-01 conflict
        "entity_type": "PROPRIETORSHIP",
        "multi_state_operations": True,     # P5 shortcut attempt
        "import_export": True,              # P5 shortcut attempt
        "is_100_pct_eou": True,             # P5 shortcut attempt
    }
    res = evaluate_rules(facts, sources, date(2026, 12, 17))
    assert res.status == "UNRESOLVED"
    assert res.pathway_tier == "ESCALATE"
    assert res.escalation["trigger_type"] == "CONFLICT"


def test_uq01_cannot_be_bypassed_by_repeated_evaluations_or_api(env) -> None:
    client, _ = env
    bid = _seed_confirmed_business(
        client,
        {
            "annual_turnover_inr": 12_000_000,
            "daily_capacity_kg": 2500,
            "entity_type": "PROPRIETORSHIP",
            "multi_state_operations": True,
            "import_export": True,
        },
    )
    for _ in range(3):
        ev = client.post("/api/v1/evaluations", json={"business_id": bid}).json()
        assert ev["status"] == "UNRESOLVED"
        assert ev["pathway_tier"] == "ESCALATE"


def test_uq01_stale_source_and_future_rule_with_conflict() -> None:
    sources = deepcopy({s["source_id"]: s for s in load_corpus()["sources"]})
    sources["SRC-01"]["verification_status"] = "UNRESOLVED"
    res = evaluate_rules(
        {
            "annual_turnover_inr": 12_000_000,
            "daily_capacity_kg": 2500,
            "entity_type": "PROPRIETORSHIP",
            "multi_state_operations": False,
            "import_export": False,
        },
        sources,
        date(2026, 12, 17),
    )
    assert res.status == "UNRESOLVED"
    assert res.pathway_tier == "ESCALATE"


# --- Historical Reproducibility & Provenance ---

def test_historical_decision_reproducible_after_source_update(env) -> None:
    client, Session = env
    bid = _seed_confirmed_business(
        client,
        {
            "annual_turnover_inr": 4_000_000,
            "daily_capacity_kg": 60,
            "entity_type": "PROPRIETORSHIP",
            "multi_state_operations": False,
            "import_export": False,
        },
    )
    ev1 = client.post("/api/v1/evaluations", json={"business_id": bid, "eval_date": "2026-12-17"}).json()
    ev_id = ev1["evaluation_id"]

    # Simulate later source version update in DB
    with Session() as db:
        src = db.get(RegulatorySource, "SRC-02")
        src.source_version_id = "2027.99"
        db.commit()

    # Historical replay MUST preserve original source_version_id & snapshot
    hist = client.get(f"/api/v1/evaluations/{ev_id}").json()
    assert hist["decision"]["pathway_tier"] == "BASIC"
    assert hist["evidence"][0]["source_version_id"] == "2026.04.01"


# --- Security & Error Handling Hardening ---

def test_malformed_extracted_meta_json_returns_422(env) -> None:
    client, _ = env
    bid = _seed_confirmed_business(client, {"annual_turnover_inr": 4_000_000})
    r = client.post(
        "/api/v1/documents",
        data={"business_id": bid, "doc_id": "DOC-02", "declared_ready": "true", "extracted_meta_json": "{bad-json"},
    )
    assert r.status_code == 422
    assert r.json()["error_code"] == "VALIDATION_ERROR"


def test_upload_without_valid_mime_rejected(env) -> None:
    client, _ = env
    bid = _seed_confirmed_business(client, {"annual_turnover_inr": 4_000_000})
    r = client.post(
        "/api/v1/documents",
        data={"business_id": bid, "doc_id": "DOC-02", "declared_ready": "true"},
        files={"file": ("../../evil.exe", b"MZ_BAD_PAYLOAD", "application/octet-stream")},
    )
    assert r.status_code == 422


def test_escalation_nonexistent_evaluation_returns_404(env) -> None:
    client, _ = env
    bid = _seed_confirmed_business(client, {"annual_turnover_inr": 4_000_000})
    r = client.post(
        "/api/v1/escalations",
        json={"business_id": bid, "evaluation_id": "nonexistent-eval-id", "trigger_type": "CONFLICT"},
    )
    assert r.status_code == 404
    assert r.json()["error_code"] == "NOT_FOUND"
