"""Phase 14 tests: Realistic synthetic MSME packaged-snack scenarios, 6-language evaluation, and E2E demo validation."""

from copy import deepcopy
from datetime import date
import json

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from backend.app.corpus.loader import filter_sources_by_date, load_corpus
from backend.app.db.seed import init_db_and_seed
from backend.app.db.session import create_db_engine, get_db
from backend.app.engine.rule_engine import evaluate_rules
from backend.app.main import create_app
from tests.test_phase8_4_decision_pack_export import _extract_pdf_unicode_text

EVAL_DATE = date(2026, 12, 17)


@pytest.fixture()
def env(tmp_path):
    eng = create_db_engine(f"sqlite:///{tmp_path / 'phase14_demo.db'}")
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


def _confirm_all(client: TestClient, bid: str, facts_payload: list[dict]) -> None:
    created = client.post(f"/api/v1/businesses/{bid}/facts", json={"facts": facts_payload}).json()["facts"]
    for f in created:
        assert client.post(f"/api/v1/facts/{f['fact_id']}/confirm", json={"confirmed": True}).status_code == 200


@pytest.mark.parametrize(
    ("scenario_name", "facts", "expected_tier", "expected_status", "expected_sources"),
    [
        (
            "SYNTH-01: Small packaged-snack manufacturer (<= 1.5 Cr, <= 100 kg/day)",
            {
                "annual_turnover_inr": 4_000_000,
                "daily_capacity_kg": 60,
                "entity_type": "PROPRIETORSHIP",
                "multi_state_operations": False,
                "import_export": False,
            },
            "BASIC",
            "APPLICABLE",
            {"SRC-02"},
        ),
        (
            "SYNTH-02: Growing manufacturer just above 1.5 Cr threshold",
            {
                "annual_turnover_inr": 15_500_000,
                "daily_capacity_kg": 90,
                "entity_type": "PARTNERSHIP",
                "multi_state_operations": False,
                "import_export": False,
            },
            "STATE",
            "APPLICABLE",
            {"SRC-02"},
        ),
        (
            "SYNTH-03: High-capacity manufacturer (> 2 MT/day and > 50 Cr)",
            {
                "annual_turnover_inr": 550_000_000,
                "daily_capacity_kg": 2500,
                "entity_type": "PVT_LTD",
                "multi_state_operations": False,
                "import_export": False,
            },
            "CENTRAL",
            "APPLICABLE",
            {"SRC-02"},
        ),
        (
            "SYNTH-04: Import/export packaged-snacks business",
            {
                "annual_turnover_inr": 5_000_000,
                "daily_capacity_kg": 50,
                "entity_type": "PROPRIETORSHIP",
                "multi_state_operations": False,
                "import_export": True,
            },
            "CENTRAL",
            "APPLICABLE",
            {"SRC-01"},
        ),
        (
            "SYNTH-05: Multi-state packaged-snacks operations",
            {
                "annual_turnover_inr": 6_000_000,
                "daily_capacity_kg": 80,
                "entity_type": "LLP",
                "multi_state_operations": True,
                "import_export": False,
            },
            "CENTRAL",
            "APPLICABLE",
            {"SRC-01"},
        ),
        (
            "SYNTH-06: Missing required capacity triggers clarification",
            {
                "annual_turnover_inr": 8_000_000,
                "daily_capacity_kg": None,
                "entity_type": "PROPRIETORSHIP",
                "multi_state_operations": False,
                "import_export": False,
            },
            "NEEDS_CLARIFICATION",
            "UNRESOLVED",
            set(),
        ),
        (
            "SYNTH-07: UQ-01 unresolved regulatory conflict (> 2 MT/day, <= 50 Cr)",
            {
                "annual_turnover_inr": 12_000_000,
                "daily_capacity_kg": 2500,
                "entity_type": "PROPRIETORSHIP",
                "multi_state_operations": False,
                "import_export": False,
            },
            "ESCALATE",
            "UNRESOLVED",
            {"SRC-01", "SRC-02"},
        ),
        (
            "SYNTH-08: Contradictory installed vs actual production crossing 2 MT/day",
            {
                "annual_turnover_inr": 30_000_000,
                "daily_capacity_kg": 2200,
                "actual_production_kg_day": 1500,
                "entity_type": "PVT_LTD",
                "multi_state_operations": False,
                "import_export": False,
            },
            "ESCALATE",
            "UNRESOLVED",
            {"SRC-01", "SRC-02"},
        ),
    ],
)
def test_synthetic_packaged_snack_scenarios(
    scenario_name: str, facts: dict, expected_tier: str, expected_status: str, expected_sources: set[str]
) -> None:
    """Verify deterministic eligibility and source traceability across realistic synthetic MSME scenarios."""
    corpus = load_corpus()
    sources = {s["source_id"]: s for s in corpus["sources"]}
    res = evaluate_rules(facts, sources, EVAL_DATE)
    assert res.pathway_tier == expected_tier, scenario_name
    assert res.status == expected_status, scenario_name
    assert {e.source_id for e in res.evidence_specs} == expected_sources, scenario_name


def test_future_and_superseded_source_isolation_scenario() -> None:
    """SYNTH-09: Future-dated (2027-07-01) and superseded (12L) sources never distort 2026 eligibility."""
    corpus = load_corpus()
    active, future, superseded = filter_sources_by_date(corpus["sources"], EVAL_DATE)
    assert {s["source_id"] for s in future} == {"SRC-06"}
    assert {s["source_id"] for s in superseded} == {"SRC-01-LEGACY-12L"}
    assert {s["source_id"] for s in active}.isdisjoint({"SRC-06", "SRC-01-LEGACY-12L"})

    # Pre-2026-04-01 evaluation fails closed rather than applying post-2026 thresholds
    sources_map = deepcopy({s["source_id"]: s for s in corpus["sources"]})
    pre_res = evaluate_rules(
        {
            "annual_turnover_inr": 4_000_000,
            "daily_capacity_kg": 60,
            "entity_type": "PROPRIETORSHIP",
            "multi_state_operations": False,
            "import_export": False,
        },
        sources_map,
        date(2026, 3, 31),
    )
    assert pre_res.pathway_tier == "ESCALATE"
    assert pre_res.status == "UNRESOLVED"


def test_complete_hackathon_demo_walkthrough_synthetic(env: TestClient) -> None:
    """Complete E2E synthetic demo: Business -> Intake -> Confirm -> Eval -> Pack -> PDF/JSON -> Mock App -> Checklist -> Escalation."""
    bid = env.post(
        "/api/v1/businesses",
        json={
            "business_name": "Demo Synthetic Namkeen Works",
            "primary_activity": "packaged_snacks_manufacturing",
            "operating_states": ["GJ"],
            "preferred_lang": "gu",
            "entity_type": "PROPRIETORSHIP",
        },
    ).json()["business_id"]

    # 1. Text intake in Gujarati (ASR fallback remains honest in offline mode)
    r_asr = env.post(
        "/api/v1/language/transcribe",
        data={"business_id": bid, "lang": "gu"},
        files={"audio": ("demo.wav", b"RIFF\x24\x00\x00\x00WAVEfmt ", "audio/wav")},
    )
    assert r_asr.status_code == 200
    assert r_asr.json()["fallback_used"] is True

    r_in = env.post(
        "/api/v1/language/intake",
        json={"business_id": bid, "lang": "gu", "transcript": "મારું ટર્નઓવર 80 લાખ અને રોજની ક્ષમતા 60 કિલો છે"},
    )
    assert r_in.status_code == 201
    drafts = r_in.json()["candidate_facts"]
    assert len(drafts) == 2

    # Unconfirmed drafts must NOT affect eligibility
    pre_eval = env.post("/api/v1/evaluations", json={"business_id": bid, "eval_date": "2026-12-17"}).json()
    assert pre_eval["pathway_tier"] == "NEEDS_CLARIFICATION"

    for d in drafts:
        assert env.post(f"/api/v1/facts/{d['fact_id']}/confirm", json={"confirmed": True}).status_code == 200
    _confirm_all(
        env,
        bid,
        [
            {"fact_key": "entity_type", "value": "PROPRIETORSHIP"},
            {"fact_key": "multi_state_operations", "value": False},
            {"fact_key": "import_export", "value": False},
        ],
    )

    # 2. Deterministic Evaluation -> BASIC
    ev = env.post("/api/v1/evaluations", json={"business_id": bid, "eval_date": "2026-12-17"}).json()
    assert ev["pathway_tier"] == "BASIC"
    assert ev["status"] == "APPLICABLE"

    # 3. Decision Pack + JSON & PDF Exports
    pack = env.post("/api/v1/decision-packs", json={"business_id": bid}).json()
    r_json = env.get(f"/api/v1/decision-packs/{pack['pack_id']}/export/json", params={"business_id": bid})
    r_pdf = env.get(f"/api/v1/decision-packs/{pack['pack_id']}/export/pdf", params={"business_id": bid})
    assert json.loads(r_json.content.decode("utf-8")) == pack
    assert pack["pack_sha256"] in _extract_pdf_unicode_text(r_pdf.content)

    # 4. Mock Application & Document Checklist
    mock_app = env.get(f"/api/v1/businesses/{bid}/mock-application").json()
    assert mock_app["form_type"] == "FORM_A"
    assert mock_app["is_official_foscos_submission"] is False

    # 5. Escalation (simulate UQ-01 escalation after capacity correction)
    cap_fid = next(f["fact_id"] for f in drafts if f["fact_key"] == "daily_capacity_kg")
    assert env.post(
        f"/api/v1/facts/{cap_fid}/correct",
        json={"corrected_value": 2500.0, "unit": "kg/day", "reason": "Demo UQ-01 check"},
    ).status_code == 200
    ev_uq01 = env.post("/api/v1/evaluations", json={"business_id": bid, "eval_date": "2026-12-17"}).json()
    assert ev_uq01["pathway_tier"] == "ESCALATE"
    assert ev_uq01["escalation"]["trigger_type"] == "CONFLICT"
