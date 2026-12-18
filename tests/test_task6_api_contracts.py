"""Task 6 tests: FastAPI /api/v1/* contract tests, error envelopes, and historical reproducibility."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from backend.app.db.seed import init_db_and_seed
from backend.app.db.session import create_db_engine, get_db
from backend.app.main import create_app


@pytest.fixture()
def client(tmp_path):
    eng = create_db_engine(f"sqlite:///{tmp_path / 'api_test.db'}")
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


def test_api_business_fact_confirm_and_evaluation_reproducibility(client: TestClient) -> None:
    r_biz = client.post(
        "/api/v1/businesses",
        json={"business_name": "Annapurna Crunch", "primary_activity": "packaged_snacks_manufacturing", "operating_states": ["MH"], "preferred_lang": "hi"},
    )
    assert r_biz.status_code == 201
    bid = r_biz.json()["business_id"]

    # Submit unconfirmed facts
    r_facts = client.post(
        f"/api/v1/businesses/{bid}/facts",
        json={
            "facts": [
                {"fact_key": "annual_turnover_inr", "value": 4_000_000, "unit": "INR"},
                {"fact_key": "daily_capacity_kg", "value": 250, "unit": "kg/day"},
                {"fact_key": "entity_type", "value": "PROPRIETORSHIP"},
                {"fact_key": "multi_state_operations", "value": False},
                {"fact_key": "import_export", "value": False},
            ]
        },
    )
    assert r_facts.status_code == 201
    facts = r_facts.json()["facts"]

    # Before confirmation, evaluation MUST NOT treat unconfirmed facts as confirmed
    r_unconf = client.post("/api/v1/evaluations", json={"business_id": bid, "eval_date": "2026-12-17"})
    assert r_unconf.status_code == 200
    assert r_unconf.json()["pathway_tier"] == "NEEDS_CLARIFICATION"

    # Confirm all facts
    for f in facts:
        rc = client.post(f"/api/v1/facts/{f['fact_id']}/confirm", json={"confirmed": True})
        assert rc.status_code == 200

    r_eval = client.post("/api/v1/evaluations", json={"business_id": bid, "eval_date": "2026-12-17"})
    assert r_eval.status_code == 200
    ev = r_eval.json()
    assert ev["pathway_tier"] == "STATE"
    assert ev["status"] == "APPLICABLE"

    # Historical reproduction
    r_hist = client.get(f"/api/v1/evaluations/{ev['evaluation_id']}")
    assert r_hist.status_code == 200
    assert len(r_hist.json()["normalized_facts_hash"]) == 64


def test_api_validation_error_envelope(client: TestClient) -> None:
    r = client.post("/api/v1/language/translate", json={"text": "hello", "source_lang": "xx", "target_lang": "en"})
    assert r.status_code == 422
    assert r.json()["error_code"] == "VALIDATION_ERROR"
