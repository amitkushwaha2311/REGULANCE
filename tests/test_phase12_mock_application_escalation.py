"""Phase 12 tests: Structured Mock Application, 5-status Document Checklist, Escalation Workflow, and Access/Audit Controls."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from backend.app.db.models import AuditEvent
from backend.app.db.seed import init_db_and_seed
from backend.app.db.session import create_db_engine, get_db
from backend.app.main import create_app


@pytest.fixture()
def env(tmp_path):
    eng = create_db_engine(f"sqlite:///{tmp_path / 'phase12_test.db'}")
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


def _create_business(client: TestClient, name: str = "Kesar Snacks") -> str:
    return client.post(
        "/api/v1/businesses",
        json={
            "business_name": name,
            "primary_activity": "packaged_snacks_manufacturing",
            "operating_states": ["GJ"],
            "preferred_lang": "gu",
            "entity_type": "PROPRIETORSHIP",
        },
    ).json()["business_id"]


def _confirm_facts(client: TestClient, bid: str, *, turnover: float, capacity: float) -> None:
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


def test_mock_application_confirmed_vs_unconfirmed_and_tiers(env) -> None:
    """Unconfirmed facts never enter mapped_fields; Form A / Form B unlocked only when eligible."""
    client, _ = env
    bid = _create_business(client)

    # Unconfirmed facts only -> mapped_fields is None, unconfirmed_fact_keys populated
    client.post(
        f"/api/v1/businesses/{bid}/facts",
        json={"facts": [{"fact_key": "annual_turnover_inr", "value": 4_000_000, "unit": "INR"}]},
    )
    app_pre = client.get(f"/api/v1/businesses/{bid}/mock-application").json()
    assert app_pre["is_official_foscos_submission"] is False
    assert app_pre["form_type"] is None
    assert app_pre["mapped_fields"] is None
    assert "annual_turnover_inr" in app_pre["unconfirmed_fact_keys"]
    assert "annual_turnover_inr" in app_pre["missing_facts"]

    # Confirm BASIC facts & evaluate -> FORM_A mapped, non-official disclaimer present
    _confirm_facts(client, bid, turnover=4_000_000, capacity=60)
    assert client.post("/api/v1/evaluations", json={"business_id": bid, "eval_date": "2026-12-17"}).status_code == 200
    app_basic = client.get(f"/api/v1/businesses/{bid}/mock-application").json()
    assert app_basic["pathway_tier"] == "BASIC"
    assert app_basic["form_type"] == "FORM_A"
    assert app_basic["mapped_fields"]["annual_turnover_inr"] == 4_000_000
    assert "NOT SUBMITTED TO FoSCoS" in app_basic["disclaimer"]


def test_document_checklist_statuses_and_no_auto_verify_on_upload(env) -> None:
    """Uploads become PROVIDED (never VERIFIED automatically); explicit review transitions to VERIFIED or REJECTED."""
    client, TestSession = env
    bid = _create_business(client)
    _confirm_facts(client, bid, turnover=4_000_000, capacity=60)
    assert client.post("/api/v1/evaluations", json={"business_id": bid, "eval_date": "2026-12-17"}).status_code == 200

    # Initial checklist: DOC-01 is REQUIRED, DOC-12 (Pvt Ltd) is NOT_APPLICABLE
    initial = {d["doc_id"]: d for d in client.get(f"/api/v1/documents/checklist/{bid}").json()["checklist"]}
    assert initial["DOC-01"]["document_status"] == "REQUIRED"
    assert initial["DOC-12"]["document_status"] == "NOT_APPLICABLE"

    # Upload DOC-01 -> document_status MUST be PROVIDED, NOT VERIFIED
    r_up = client.post(
        "/api/v1/documents",
        data={"business_id": bid, "doc_id": "DOC-01", "declared_ready": "true"},
        files={"file": ("form_a.pdf", b"%PDF-1.4 sample", "application/pdf")},
    )
    assert r_up.status_code == 201
    up_body = r_up.json()
    assert up_body["document_status"] == "PROVIDED"
    rec_id = up_body["doc_record_id"]

    # Explicit verification -> VERIFIED
    r_ver = client.post(
        f"/api/v1/documents/{rec_id}/verify",
        json={"business_id": bid, "decision": "VERIFIED", "reviewer": "qa_reviewer", "notes": "Signed form checked"},
    )
    assert r_ver.status_code == 200
    assert r_ver.json()["document_status"] == "VERIFIED"
    assert r_ver.json()["review_provenance"]["reviewer"] == "qa_reviewer"

    # Upload DOC-02 and explicitly reject -> REJECTED
    rec2_id = client.post(
        "/api/v1/documents",
        data={"business_id": bid, "doc_id": "DOC-02", "declared_ready": "true"},
        files={"file": ("id.pdf", b"%PDF-1.4 id", "application/pdf")},
    ).json()["doc_record_id"]
    r_rej = client.post(
        f"/api/v1/documents/{rec2_id}/verify",
        json={"business_id": bid, "decision": "REJECTED", "reviewer": "qa_reviewer", "notes": "Blurry scan"},
    )
    assert r_rej.status_code == 200
    assert r_rej.json()["document_status"] == "REJECTED"

    with TestSession() as db:
        events = {e.event_type for e in db.scalars(select(AuditEvent).where(AuditEvent.profile_id == bid)).all()}
        assert {"DOCUMENT_UPDATED", "DOCUMENT_VERIFIED", "DOCUMENT_REJECTED"}.issubset(events)


def test_escalation_workflow_evidence_requirement_uq01_non_bypass_and_isolation(env) -> None:
    """Escalations support OPEN->UNDER_REVIEW->RESOLVED->CLOSED, require evidence, block UQ-01 bypass, and isolate businesses."""
    client, TestSession = env
    bid_a = _create_business(client, name="Owner A")
    bid_b = _create_business(client, name="Owner B")

    # 1. UQ-01 escalation -> non-bypassable (cannot be RESOLVED)
    _confirm_facts(client, bid_a, turnover=12_000_000, capacity=2500)
    ev_uq01 = client.post("/api/v1/evaluations", json={"business_id": bid_a, "eval_date": "2026-12-17"}).json()
    assert ev_uq01["pathway_tier"] == "ESCALATE"
    uq01_esc_id = ev_uq01["escalation"]["escalation_id"]

    # Cross-business access blocked (403)
    assert client.get(f"/api/v1/escalations/{uq01_esc_id}", params={"business_id": bid_b}).status_code == 403
    assert (
        client.patch(
            f"/api/v1/escalations/{uq01_esc_id}",
            json={"business_id": bid_b, "status": "UNDER_REVIEW", "assigned_reviewer": "fsm_1"},
        ).status_code
        == 403
    )

    # Owner A moves UQ-01 to UNDER_REVIEW, but attempting RESOLVED -> 409 NON_BYPASSABLE_CONFLICT
    r_rev = client.patch(
        f"/api/v1/escalations/{uq01_esc_id}",
        json={"business_id": bid_a, "status": "UNDER_REVIEW", "assigned_reviewer": "fsm_officer"},
    )
    assert r_rev.status_code == 200
    assert r_rev.json()["status"] == "UNDER_REVIEW"

    r_bypass = client.patch(
        f"/api/v1/escalations/{uq01_esc_id}",
        json={
            "business_id": bid_a,
            "status": "RESOLVED",
            "assigned_reviewer": "fsm_officer",
            "resolution_notes": "Attempt bypass",
            "resolution_evidence": ["manual-override"],
        },
    )
    assert r_bypass.status_code == 409
    assert r_bypass.json()["error_code"] == "NON_BYPASSABLE_CONFLICT"

    # 2. Manual LOW_CONFIDENCE escalation for Owner B -> requires evidence, then RESOLVED -> CLOSED
    _confirm_facts(client, bid_b, turnover=4_000_000, capacity=60)
    ev_b = client.post("/api/v1/evaluations", json={"business_id": bid_b, "eval_date": "2026-12-17"}).json()
    esc_b = client.post(
        "/api/v1/escalations",
        json={"business_id": bid_b, "evaluation_id": ev_b["evaluation_id"], "trigger_type": "LOW_CONFIDENCE", "notes": "Verify unit"},
    ).json()
    esc_b_id = esc_b["escalation_id"]
    assert esc_b["status"] == "OPEN"

    # Resolving without evidence -> 422 RESOLUTION_EVIDENCE_REQUIRED
    r_no_ev = client.patch(
        f"/api/v1/escalations/{esc_b_id}",
        json={"business_id": bid_b, "status": "RESOLVED", "assigned_reviewer": "qa_lead"},
    )
    assert r_no_ev.status_code == 422
    assert r_no_ev.json()["error_code"] == "RESOLUTION_EVIDENCE_REQUIRED"

    # Resolving with documented evidence -> RESOLVED, then CLOSED
    r_res = client.patch(
        f"/api/v1/escalations/{esc_b_id}",
        json={
            "business_id": bid_b,
            "status": "RESOLVED",
            "assigned_reviewer": "qa_lead",
            "resolution_notes": "Verified capacity invoice",
            "resolution_evidence": ["DOC-07:invoice-2026-01"],
        },
    )
    assert r_res.status_code == 200
    assert r_res.json()["status"] == "RESOLVED"
    assert r_res.json()["resolved_at"] is not None

    r_closed = client.patch(
        f"/api/v1/escalations/{esc_b_id}",
        json={"business_id": bid_b, "status": "CLOSED", "assigned_reviewer": "qa_lead"},
    )
    assert r_closed.status_code == 200
    assert r_closed.json()["status"] == "CLOSED"

    with TestSession() as db:
        events = {e.event_type for e in db.scalars(select(AuditEvent).where(AuditEvent.profile_id == bid_b)).all()}
        assert {"ESCALATION_CREATED", "ESCALATION_UPDATED"}.issubset(events)
