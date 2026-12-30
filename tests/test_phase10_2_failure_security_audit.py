"""Phase 10.2 tests: Provider failure recovery, idempotency, DB rollback/FK consistency, security, and audit completeness."""

from concurrent.futures import ThreadPoolExecutor

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from backend.app.core.logging import format_structured_log
from backend.app.db.models import AuditEvent, BusinessProfile, Decision, DecisionPack, Evidence
from backend.app.db.seed import init_db_and_seed
from backend.app.db.session import create_db_engine, get_db
from backend.app.language.providers import (
    AI4BharatASRProvider,
    AI4BharatTranslationProvider,
    AI4BharatTTSProvider,
)
from backend.app.main import create_app
from backend.app.services.decision_pack_service import generate_and_persist_decision_pack
from backend.app.services.evaluation_service import run_evaluation


@pytest.fixture()
def env(tmp_path):
    eng = create_db_engine(f"sqlite:///{tmp_path / 'phase10_2_test.db'}")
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


def _create_business(client: TestClient, name: str = "Phase 10.2 Snacks") -> str:
    r = client.post(
        "/api/v1/businesses",
        json={
            "business_name": name,
            "primary_activity": "packaged_snacks_manufacturing",
            "operating_states": ["MH"],
            "preferred_lang": "hi",
            "entity_type": "PROPRIETORSHIP",
        },
    )
    assert r.status_code == 201
    return r.json()["business_id"]


def _confirm_all_basic_facts(client: TestClient, bid: str) -> list[dict]:
    facts = client.post(
        f"/api/v1/businesses/{bid}/facts",
        json={
            "facts": [
                {"fact_key": "annual_turnover_inr", "value": 4_000_000, "unit": "INR"},
                {"fact_key": "daily_capacity_kg", "value": 60, "unit": "kg/day"},
                {"fact_key": "entity_type", "value": "PROPRIETORSHIP"},
                {"fact_key": "multi_state_operations", "value": False},
                {"fact_key": "import_export", "value": False},
            ]
        },
    ).json()["facts"]
    for f in facts:
        assert client.post(f"/api/v1/facts/{f['fact_id']}/confirm", json={"confirmed": True}).status_code == 200
    return facts


def test_transient_provider_retry_recovers_and_non_transient_fails_honestly() -> None:
    """Transient 503/timeout retries once safely; 400 client error does NOT retry and fails honestly."""
    asr_calls = {"count": 0}

    def _asr_transient_then_ok(_req: httpx.Request) -> httpx.Response:
        asr_calls["count"] += 1
        if asr_calls["count"] == 1:
            return httpx.Response(503, json={"error": "transient"})
        return httpx.Response(200, json={"transcript": "मेरा टर्नओवर 40 लाख है", "confidence": 0.92})

    res_asr = AI4BharatASRProvider(
        endpoint_url="https://example.test/asr",
        max_retries=1,
        http_client=httpx.Client(transport=httpx.MockTransport(_asr_transient_then_ok)),
    ).transcribe(b"RIFF\x24\x00\x00\x00WAVEfmt ", "hi")
    assert asr_calls["count"] == 2
    assert res_asr["fallback_used"] is False
    assert res_asr["raw_transcript"] == "मेरा टर्नओवर 40 लाख है"

    nmt_calls = {"count": 0}

    def _nmt_client_error(_req: httpx.Request) -> httpx.Response:
        nmt_calls["count"] += 1
        return httpx.Response(400, json={"error": "bad request"})

    res_nmt = AI4BharatTranslationProvider(
        endpoint_url="https://example.test/nmt",
        max_retries=1,
        http_client=httpx.Client(transport=httpx.MockTransport(_nmt_client_error)),
    ).translate("मेरा टर्नओवर 40 लाख है", "hi", "en")
    assert nmt_calls["count"] == 1
    assert res_nmt["fallback_used"] is True
    assert res_nmt["provider_error"] == "PROVIDER_UNAVAILABLE"

    tts_calls = {"count": 0}

    def _tts_connect_error(_req: httpx.Request) -> httpx.Response:
        tts_calls["count"] += 1
        raise httpx.ConnectError("network down")

    res_tts = AI4BharatTTSProvider(
        endpoint_url="https://example.test/tts",
        max_retries=1,
        http_client=httpx.Client(transport=httpx.MockTransport(_tts_connect_error)),
    ).synthesize("Form A", "hi")
    assert tts_calls["count"] == 2
    assert res_tts["tts_available"] is False
    assert res_tts["fallback_used"] is True
    assert res_tts["provider_error"] == "PROVIDER_UNAVAILABLE"


def test_idempotent_decision_pack_and_superseded_draft_conflict(env) -> None:
    """Repeated identical DecisionPack creation is idempotent; superseded drafts cannot be confirmed."""
    client, TestSession = env
    bid = _create_business(client)

    # Draft 1 for annual_turnover_inr is superseded by Draft 2 before confirmation
    draft1 = client.post(
        f"/api/v1/businesses/{bid}/facts",
        json={"facts": [{"fact_key": "annual_turnover_inr", "value": 3_000_000, "unit": "INR"}]},
    ).json()["facts"][0]
    _confirm_all_basic_facts(client, bid)

    # Confirming superseded draft1 MUST return 409 CONFLICT and never overwrite confirmed fact
    r_sup = client.post(f"/api/v1/facts/{draft1['fact_id']}/confirm", json={"confirmed": True})
    assert r_sup.status_code == 409
    assert r_sup.json()["error_code"] == "CONFLICT"

    biz = client.get(f"/api/v1/businesses/{bid}").json()
    turnover_confirmed = [f for f in biz["confirmed_facts"] if f["fact_key"] == "annual_turnover_inr"]
    assert len(turnover_confirmed) == 1
    assert turnover_confirmed[0]["value"] == 4_000_000

    assert client.post("/api/v1/evaluations", json={"business_id": bid, "eval_date": "2026-12-17"}).status_code == 200
    pack1 = client.post("/api/v1/decision-packs", json={"business_id": bid}).json()
    pack2 = client.post("/api/v1/decision-packs", json={"business_id": bid}).json()
    assert pack1["pack_id"] == pack2["pack_id"]
    with TestSession() as db:
        assert len(db.scalars(select(DecisionPack).where(DecisionPack.profile_id == bid)).all()) == 1


def test_concurrent_confirmations_leave_single_active_fact(env) -> None:
    """Concurrent confirmations of two drafts for the same fact_key must leave at most one active confirmed fact."""
    client, _ = env
    bid = _create_business(client)
    f1 = client.post(
        f"/api/v1/businesses/{bid}/facts",
        json={"facts": [{"fact_key": "annual_turnover_inr", "value": 4_000_000, "unit": "INR"}]},
    ).json()["facts"][0]
    f2 = client.post(
        f"/api/v1/businesses/{bid}/facts",
        json={"facts": [{"fact_key": "annual_turnover_inr", "value": 8_000_000, "unit": "INR"}]},
    ).json()["facts"][0]

    def _confirm(fid: str) -> int:
        return client.post(f"/api/v1/facts/{fid}/confirm", json={"confirmed": True}).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        codes = list(pool.map(_confirm, [f1["fact_id"], f2["fact_id"]]))
    assert all(c in {200, 409} for c in codes)

    biz = client.get(f"/api/v1/businesses/{bid}").json()
    active_confirmed = [f for f in biz["confirmed_facts"] if f["fact_key"] == "annual_turnover_inr"]
    assert len(active_confirmed) == 1


def test_partial_failure_transaction_rollback_and_fk_restriction(env, monkeypatch) -> None:
    """Simulated commit failure during evaluation or pack creation must roll back without partial records."""
    client, TestSession = env
    bid = _create_business(client)
    _confirm_all_basic_facts(client, bid)

    with TestSession() as db:
        prof = db.get(BusinessProfile, bid)
        assert prof is not None

        def _boom():
            raise RuntimeError("Simulated commit failure")

        monkeypatch.setattr(db, "commit", _boom)
        with pytest.raises(RuntimeError, match="Simulated commit failure"):
            run_evaluation(db, profile=prof)
        db.rollback()

    with TestSession() as db:
        assert db.scalars(select(Decision).where(Decision.profile_id == bid)).all() == []
        assert db.scalars(select(Evidence)).all() == []

    # Now succeed, create pack, and verify FK restriction blocks BusinessProfile deletion
    assert client.post("/api/v1/evaluations", json={"business_id": bid, "eval_date": "2026-12-17"}).status_code == 200
    with TestSession() as db:
        prof = db.get(BusinessProfile, bid)
        assert prof is not None

        def _boom_pack():
            raise RuntimeError("Simulated pack commit failure")

        monkeypatch.setattr(db, "commit", _boom_pack)
        with pytest.raises(RuntimeError, match="Simulated pack commit failure"):
            generate_and_persist_decision_pack(db, profile=prof)
        db.rollback()

    with TestSession() as db:
        assert db.scalars(select(DecisionPack).where(DecisionPack.profile_id == bid)).all() == []
        prof = db.get(BusinessProfile, bid)
        db.delete(prof)
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()


def test_security_pii_masking_malformed_json_and_audit_completeness(env) -> None:
    """Verify malformed JSON 422, PII log masking, unauthorized/tampered audit events, and full lifecycle audits."""
    client, TestSession = env
    bid_a = _create_business(client, name="Owner A")
    bid_b = _create_business(client, name="Owner B")
    facts = _confirm_all_basic_facts(client, bid_a)

    # Correct one fact -> FACT_CORRECTED
    assert (
        client.post(
            f"/api/v1/facts/{facts[0]['fact_id']}/correct",
            json={"corrected_value": 5_000_000, "unit": "INR", "reason": "Audited"},
        ).status_code
        == 200
    )
    assert client.post("/api/v1/evaluations", json={"business_id": bid_a, "eval_date": "2026-12-17"}).status_code == 200
    pack_a = client.post("/api/v1/decision-packs", json={"business_id": bid_a}).json()
    assert client.get(f"/api/v1/decision-packs/{pack_a['pack_id']}/export/json", params={"business_id": bid_a}).status_code == 200

    # Cross-business unauthorized access -> 403 + DECISION_PACK_ACCESS_DENIED audit event
    r_denied = client.get(f"/api/v1/decision-packs/{pack_a['pack_id']}/export/pdf", params={"business_id": bid_b})
    assert r_denied.status_code == 403

    # Tampered pack -> 409 + DECISION_PACK_INTEGRITY_FAILED audit event
    with TestSession() as db:
        row = db.get(DecisionPack, pack_a["pack_id"])
        assert row is not None
        tampered = dict(row.pack_json)
        tampered["next_steps"] = ["Tampered"]
        row.pack_json = tampered
        db.commit()
    assert client.get(f"/api/v1/decision-packs/{pack_a['pack_id']}", params={"business_id": bid_a}).status_code == 409

    # Malformed JSON -> 422 VALIDATION_ERROR
    r_bad_json = client.post("/api/v1/businesses", content=b"{invalid json", headers={"Content-Type": "application/json"})
    assert r_bad_json.status_code == 422
    assert r_bad_json.json()["error_code"] == "VALIDATION_ERROR"

    # PII masking in structured logs
    log_line = format_structured_log(
        severity="INFO",
        correlation_id="cid-1",
        route="/api/v1/businesses",
        query_string="token=secret-tok&phone=9876543210",
        method="POST",
        status_code=200,
        duration_ms=1.2,
        message="Aadhaar 1234 5678 9012 PAN ABCDE1234F email owner@example.com",
    )
    for sensitive in ("secret-tok", "9876543210", "1234 5678 9012", "ABCDE1234F", "owner@example.com"):
        assert sensitive not in log_line

    # Verify complete audit event types recorded for Owner A
    with TestSession() as db:
        event_types = {
            e.event_type for e in db.scalars(select(AuditEvent).where(AuditEvent.profile_id == bid_a)).all()
        }
        assert {
            "BUSINESS_CREATED",
            "FACTS_CREATED",
            "FACT_CONFIRMED",
            "FACT_CORRECTED",
            "EVALUATION_COMPLETED",
            "DECISION_PACK_CREATED",
            "DECISION_PACK_EXPORTED",
            "DECISION_PACK_ACCESS_DENIED",
            "DECISION_PACK_INTEGRITY_FAILED",
        }.issubset(event_types)
