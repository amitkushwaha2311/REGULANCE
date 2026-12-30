"""Phase 8.3 tests: Evidence-Backed Decision Pack traceability, staleness, gaps, authorization, UQ-01, and immutability."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from backend.app.db.models import AuditEvent, Decision
from backend.app.db.seed import init_db_and_seed
from backend.app.db.session import create_db_engine, get_db
from backend.app.main import create_app


@pytest.fixture()
def env(tmp_path):
    eng = create_db_engine(f"sqlite:///{tmp_path / 'phase8_3_test.db'}")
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


def _create_business(client: TestClient, name: str = "Kesar Snacks", lang: str = "hi") -> str:
    r = client.post(
        "/api/v1/businesses",
        json={
            "business_name": name,
            "primary_activity": "packaged_snacks_manufacturing",
            "operating_states": ["GJ"],
            "preferred_lang": lang,
            "entity_type": "PROPRIETORSHIP",
        },
    )
    assert r.status_code == 201
    return r.json()["business_id"]


def _confirm_standard_facts(client: TestClient, bid: str, *, turnover: float, capacity: float) -> None:
    facts = client.post(
        f"/api/v1/businesses/{bid}/facts",
        json={
            "facts": [
                {"fact_key": "annual_turnover_inr", "value": turnover, "unit": "INR"},
                {"fact_key": "daily_capacity_kg", "value": capacity, "unit": "kg/day"},
                {"fact_key": "entity_type", "value": "PROPRIETORSHIP"},
                {"fact_key": "multi_state_operations", "value": False},
                {"fact_key": "import_export", "value": False},
            ]
        },
    ).json()["facts"]
    for f in facts:
        assert client.post(f"/api/v1/facts/{f['fact_id']}/confirm", json={"confirmed": True}).status_code == 200


def test_decision_pack_full_traceability_and_audit_trail(env) -> None:
    client, TestSession = env
    bid = _create_business(client, lang="hi")

    # Intake via Phase 8.2 conversational pipeline, then confirm
    r_intake = client.post(
        "/api/v1/language/intake",
        json={"business_id": bid, "lang": "hi", "transcript": "मेरा सालाना टर्नओवर 80 लाख है और क्षमता 200 किलो प्रतिदिन है"},
    )
    assert r_intake.status_code == 201
    inter_id = r_intake.json()["interaction_id"]
    for draft in r_intake.json()["candidate_facts"]:
        assert client.post(f"/api/v1/facts/{draft['fact_id']}/confirm", json={"confirmed": True}).status_code == 200

    extra = client.post(
        f"/api/v1/businesses/{bid}/facts",
        json={
            "facts": [
                {"fact_key": "entity_type", "value": "PROPRIETORSHIP"},
                {"fact_key": "multi_state_operations", "value": False},
                {"fact_key": "import_export", "value": False},
            ]
        },
    ).json()["facts"]
    for f in extra:
        assert client.post(f"/api/v1/facts/{f['fact_id']}/confirm", json={"confirmed": True}).status_code == 200

    r_eval = client.post("/api/v1/evaluations", json={"business_id": bid, "eval_date": "2026-12-17"})
    assert r_eval.status_code == 200
    eval_id = r_eval.json()["evaluation_id"]

    r_pack = client.post("/api/v1/decision-packs", json={"business_id": bid})
    assert r_pack.status_code == 201
    pack = r_pack.json()

    assert pack["evaluation_id"] == eval_id
    assert len(pack["pack_sha256"]) == 64
    assert "NOT A GOVERNMENT SUBMISSION" in pack["disclaimer"]
    assert pack["business_profile"]["business_id"] == bid
    assert pack["evaluation"]["pathway_tier"] == "STATE"
    assert pack["evaluation"]["status"] == "APPLICABLE"
    assert pack["evaluation"]["is_stale"] is False
    assert pack["evaluation"]["rule_version_id"] == "rv_2026_12_17"
    assert "SRC-01" in pack["evaluation"]["source_versions"]

    # Confirmed facts include provenance back to language interaction and confirmation action
    confirmed_by_key = {f["fact_key"]: f for f in pack["facts_summary"]["confirmed_facts"]}
    assert confirmed_by_key["annual_turnover_inr"]["provenance"]["interaction_id"] == inter_id
    assert confirmed_by_key["annual_turnover_inr"]["provenance"]["confirmation_action"] == "CONFIRM"

    # Rule explanations include authoritative source, version, and effective date
    assert len(pack["rule_explanations"]) >= 1
    first_rule = pack["rule_explanations"][0]
    assert first_rule["source_id"]
    assert first_rule["source_version_id"]
    assert first_rule["effective_date"]
    assert first_rule["section_ref"]

    # Document gaps & actionable next steps included
    assert len(pack["documents"]["items"]) == 14
    assert any(g["gap_type"] == "DOCUMENT_GAP" for g in pack["evidence_gaps"])
    assert len(pack["next_steps"]) >= 1

    # Persisted pack retrieval & listing
    r_list = client.get(f"/api/v1/businesses/{bid}/decision-packs")
    assert r_list.status_code == 200
    assert len(r_list.json()["items"]) == 1

    r_get = client.get(f"/api/v1/decision-packs/{pack['pack_id']}", params={"business_id": bid})
    assert r_get.status_code == 200
    assert r_get.json()["pack_sha256"] == pack["pack_sha256"]

    with TestSession() as db:
        audits = db.scalars(
            select(AuditEvent).where(
                AuditEvent.profile_id == bid,
                AuditEvent.event_type == "DECISION_PACK_CREATED",
            )
        ).all()
        assert len(audits) == 1
        assert audits[0].payload_masked["pack_id"] == pack["pack_id"]


def test_stale_evaluation_and_uncertain_missing_fact_separation(env) -> None:
    client, _ = env
    bid = _create_business(client)

    # Evaluate with no confirmed facts -> NEEDS_CLARIFICATION + missing facts
    r_eval = client.post("/api/v1/evaluations", json={"business_id": bid, "eval_date": "2026-12-17"})
    assert r_eval.status_code == 200
    assert r_eval.json()["pathway_tier"] == "NEEDS_CLARIFICATION"

    # Add an unconfirmed draft fact AND confirm standard facts -> evaluation is now stale
    r_draft = client.post(
        f"/api/v1/businesses/{bid}/facts",
        json={"facts": [{"fact_key": "marketplace_seller", "value": True, "confidence": 0.55}]},
    )
    assert r_draft.status_code == 201
    _confirm_standard_facts(client, bid, turnover=22_000_000, capacity=300)

    r_pack = client.post("/api/v1/decision-packs", json={"business_id": bid})
    assert r_pack.status_code == 201
    pack = r_pack.json()

    assert pack["evaluation"]["is_stale"] is True
    assert pack["evaluation"]["stale_reason"] is not None
    assert "Re-run regulatory evaluation" in pack["next_steps"][0]
    assert len(pack["facts_summary"]["missing_facts"]) >= 1
    assert len(pack["facts_summary"]["clarifications"]) >= 1
    assert any(u["fact_key"] == "marketplace_seller" and u["user_confirmed"] is False for u in pack["facts_summary"]["uncertain_facts"])


def test_uq01_conflict_preserved_non_bypassable_in_decision_pack(env) -> None:
    client, _ = env
    bid = _create_business(client)
    _confirm_standard_facts(client, bid, turnover=12_000_000, capacity=2500)

    r_eval = client.post("/api/v1/evaluations", json={"business_id": bid, "eval_date": "2026-12-17"})
    assert r_eval.json()["pathway_tier"] == "ESCALATE"

    r_pack = client.post("/api/v1/decision-packs", json={"business_id": bid})
    assert r_pack.status_code == 201
    pack = r_pack.json()

    assert pack["evaluation"]["pathway_tier"] == "ESCALATE"
    assert pack["evaluation"]["status"] == "UNRESOLVED"
    assert pack["documents"]["readiness_state"] == "REQUIRES_HUMAN_ASSISTANCE"
    assert len(pack["escalations"]) == 1
    assert pack["escalations"][0]["trigger_type"] == "CONFLICT"
    assert any(c["resolution_status"] == "UNRESOLVED" for c in pack["conflicts"])


def test_cross_business_authorization_and_missing_evaluation_errors(env) -> None:
    client, _ = env
    bid_a = _create_business(client, name="Business A")
    bid_b = _create_business(client, name="Business B")

    # No evaluation yet -> 404
    r_no_eval = client.post("/api/v1/decision-packs", json={"business_id": bid_a})
    assert r_no_eval.status_code == 404

    _confirm_standard_facts(client, bid_a, turnover=4_000_000, capacity=60)
    eval_a = client.post("/api/v1/evaluations", json={"business_id": bid_a, "eval_date": "2026-12-17"}).json()["evaluation_id"]
    pack_a = client.post("/api/v1/decision-packs", json={"business_id": bid_a}).json()

    # Business B cannot generate pack from Business A's evaluation
    r_cross_create = client.post("/api/v1/decision-packs", json={"business_id": bid_b, "evaluation_id": eval_a})
    assert r_cross_create.status_code == 404

    # Business B cannot read Business A's pack -> 403 FORBIDDEN
    r_cross_get = client.get(f"/api/v1/decision-packs/{pack_a['pack_id']}", params={"business_id": bid_b})
    assert r_cross_get.status_code == 403
    assert r_cross_get.json()["error_code"] == "FORBIDDEN"

    # Missing business_id query param -> 422 VALIDATION_ERROR
    r_missing_bid = client.get(f"/api/v1/decision-packs/{pack_a['pack_id']}")
    assert r_missing_bid.status_code == 422


def test_immutable_evaluation_linkage_blocks_decision_deletion(env) -> None:
    client, TestSession = env
    bid = _create_business(client)
    _confirm_standard_facts(client, bid, turnover=4_000_000, capacity=60)
    eval_id = client.post("/api/v1/evaluations", json={"business_id": bid, "eval_date": "2026-12-17"}).json()["evaluation_id"]
    client.post("/api/v1/decision-packs", json={"business_id": bid})

    with TestSession() as db:
        dec = db.get(Decision, eval_id)
        assert dec is not None
        db.delete(dec)
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()
