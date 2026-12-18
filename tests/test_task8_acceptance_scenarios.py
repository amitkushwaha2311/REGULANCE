"""Task 8 Acceptance Tests: All 5 Demo Scenarios from DEMO_SCENARIOS.md end-to-end via API."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from backend.app.db.seed import init_db_and_seed
from backend.app.db.session import create_db_engine, get_db
from backend.app.main import create_app


@pytest.fixture()
def client(tmp_path):
    eng = create_db_engine(f"sqlite:///{tmp_path / 'accept_test.db'}")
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


def _create_and_confirm_facts(client: TestClient, bid: str, fact_map: dict) -> dict[str, str]:
    r = client.post(
        f"/api/v1/businesses/{bid}/facts",
        json={"facts": [{"fact_key": k, "value": v} for k, v in fact_map.items()]},
    )
    assert r.status_code == 201
    ids = {}
    for f in r.json()["facts"]:
        client.post(f"/api/v1/facts/{f['fact_id']}/confirm", json={"confirmed": True})
        ids[f["fact_key"]] = f["fact_id"]
    return ids


def test_scenario_1_changed_fact_shifts_pathway(client: TestClient) -> None:
    bid = client.post("/api/v1/businesses", json={"business_name": "Annapurna Crunch", "operating_states": ["MH"], "preferred_lang": "hi"}).json()["business_id"]
    ids = _create_and_confirm_facts(
        client,
        bid,
        {"annual_turnover_inr": 4_000_000, "daily_capacity_kg": 60, "entity_type": "PROPRIETORSHIP", "multi_state_operations": False, "import_export": False},
    )
    ev1 = client.post("/api/v1/evaluations", json={"business_id": bid}).json()
    assert ev1["pathway_tier"] == "BASIC"

    # Capacity changes to 250 kg/day -> STATE
    client.post(f"/api/v1/facts/{ids['daily_capacity_kg']}/correct", json={"corrected_value": 250, "unit": "kg/day"})
    ev2 = client.post("/api/v1/evaluations", json={"business_id": bid}).json()
    assert ev2["pathway_tier"] == "STATE"

    # Adds Dubai seasoning import -> CENTRAL
    client.post(f"/api/v1/facts/{ids['import_export']}/correct", json={"corrected_value": True})
    ev3 = client.post("/api/v1/evaluations", json={"business_id": bid}).json()
    assert ev3["pathway_tier"] == "CENTRAL"


def test_scenario_2_missing_info_and_docs(client: TestClient) -> None:
    bid = client.post("/api/v1/businesses", json={"business_name": "Shree Ganesh Namkeen", "operating_states": ["MP"], "preferred_lang": "hi"}).json()["business_id"]
    _create_and_confirm_facts(client, bid, {"annual_turnover_inr": 22_000_000})
    ev1 = client.post("/api/v1/evaluations", json={"business_id": bid}).json()
    assert ev1["pathway_tier"] == "NEEDS_CLARIFICATION"

    _create_and_confirm_facts(client, bid, {"daily_capacity_kg": 400, "entity_type": "PARTNERSHIP", "multi_state_operations": False, "import_export": False, "uses_water": True})
    ev2 = client.post("/api/v1/evaluations", json={"business_id": bid}).json()
    assert ev2["pathway_tier"] == "STATE"

    chk = client.get(f"/api/v1/documents/checklist/{bid}").json()
    by_id = {c["doc_id"]: c["checklist_state"] for c in chk["checklist"]}
    assert by_id["DOC-11"] == "MISSING"       # Partnership Deed
    assert by_id["DOC-12"] == "INAPPLICABLE"  # Pvt Ltd MoA/AoA
    assert chk["readiness_state"] == "INCOMPLETE"
    assert chk["mock_submission"]["mock_form_unlocked"] is False


def test_scenario_3_conflicting_rules_uq01_escalates(client: TestClient) -> None:
    bid = client.post("/api/v1/businesses", json={"business_name": "Kaveri Crunchies", "operating_states": ["KA"], "preferred_lang": "en"}).json()["business_id"]
    _create_and_confirm_facts(
        client,
        bid,
        {"annual_turnover_inr": 12_000_000, "daily_capacity_kg": 2500, "entity_type": "PROPRIETORSHIP", "multi_state_operations": False, "import_export": False},
    )
    ev = client.post("/api/v1/evaluations", json={"business_id": bid}).json()
    assert ev["status"] == "UNRESOLVED"
    assert ev["pathway_tier"] == "ESCALATE"
    assert ev["escalation"]["trigger_type"] == "CONFLICT"


def test_scenario_4_unmet_requirement_blocks_mock(client: TestClient) -> None:
    bid = client.post("/api/v1/businesses", json={"business_name": "Royal Bite Snacks", "operating_states": ["GJ"], "preferred_lang": "gu"}).json()["business_id"]
    _create_and_confirm_facts(
        client,
        bid,
        {"annual_turnover_inr": 25_000_000, "daily_capacity_kg": 500, "entity_type": "PROPRIETORSHIP", "multi_state_operations": False, "import_export": False, "uses_water": True, "premises_type": "RESIDENTIAL"},
    )
    ev = client.post("/api/v1/evaluations", json={"business_id": bid}).json()
    assert ev["pathway_tier"] == "STATE"
    chk = client.get(f"/api/v1/documents/checklist/{bid}").json()
    by_id = {c["doc_id"]: c["checklist_state"] for c in chk["checklist"]}
    assert by_id["DOC-03"] == "UNRESOLVED"
    assert by_id["DOC-08"] == "MISSING"
    assert chk["readiness_state"] == "UNRESOLVED"
    assert chk["mock_submission"]["mock_form_unlocked"] is False


def test_scenario_5_nutraceutical_escalates_out_of_scope(client: TestClient) -> None:
    bid = client.post("/api/v1/businesses", json={"business_name": "NutriCrunch Agro", "operating_states": ["UP", "DL", "MH", "KA"], "preferred_lang": "en"}).json()["business_id"]
    _create_and_confirm_facts(
        client,
        bid,
        {"annual_turnover_inr": 50_000_000, "daily_capacity_kg": 800, "entity_type": "PVT_LTD", "multi_state_operations": True, "import_export": True, "has_nutraceutical_or_therapeutic_claim": True},
    )
    ev = client.post("/api/v1/evaluations", json={"business_id": bid}).json()
    assert ev["status"] == "UNRESOLVED"
    assert ev["pathway_tier"] == "ESCALATE"
    assert ev["escalation"]["trigger_type"] == "OUT_OF_SCOPE"
