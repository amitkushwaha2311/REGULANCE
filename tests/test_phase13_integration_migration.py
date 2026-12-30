"""Phase 13 tests: Full-system E2E integration, non-destructive SQLite schema migration, and cross-module consistency."""

import json
import sqlite3

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import inspect
from sqlalchemy.orm import sessionmaker

from backend.app.db.models import Escalation
from backend.app.db.seed import init_db_and_seed
from backend.app.db.session import create_db_engine, get_db
from backend.app.main import create_app
from tests.test_phase8_4_decision_pack_export import _extract_pdf_unicode_text


@pytest.fixture()
def env(tmp_path):
    eng = create_db_engine(f"sqlite:///{tmp_path / 'phase13_test.db'}")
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


def test_full_system_workflow_and_cross_business_isolation(env: TestClient) -> None:
    """Business -> Intake -> Confirm -> Evaluate -> Decision Pack -> PDF/JSON -> Mock App -> Docs -> Escalation."""
    bid_a = env.post(
        "/api/v1/businesses",
        json={
            "business_name": "अन्नपूर्णा स्नैक्स",
            "operating_states": ["MH"],
            "preferred_lang": "hi",
            "entity_type": "PROPRIETORSHIP",
        },
    ).json()["business_id"]
    bid_b = env.post(
        "/api/v1/businesses",
        json={"business_name": "Other Co", "operating_states": ["GJ"], "preferred_lang": "gu"},
    ).json()["business_id"]

    # Audio (honest fallback) + Hindi text intake
    r_asr = env.post(
        "/api/v1/language/transcribe",
        data={"business_id": bid_a, "lang": "hi"},
        files={"audio": ("voice.wav", b"RIFF\x24\x00\x00\x00WAVEfmt ", "audio/wav")},
    )
    assert r_asr.status_code == 200
    assert r_asr.json()["fallback_used"] is True

    r_intake = env.post(
        "/api/v1/language/intake",
        json={
            "business_id": bid_a,
            "lang": "hi",
            "transcript": "मेरा सालाना टर्नओवर 80 लाख है और क्षमता 60 किलो प्रतिदिन है",
            "interaction_id": r_asr.json()["interaction_id"],
        },
    )
    assert r_intake.status_code == 201
    for draft in r_intake.json()["candidate_facts"]:
        assert env.post(f"/api/v1/facts/{draft['fact_id']}/confirm", json={"confirmed": True}).status_code == 200

    extra = env.post(
        f"/api/v1/businesses/{bid_a}/facts",
        json={
            "facts": [
                {"fact_key": "entity_type", "value": "PROPRIETORSHIP"},
                {"fact_key": "multi_state_operations", "value": False},
                {"fact_key": "import_export", "value": False},
            ]
        },
    ).json()["facts"]
    for f in extra:
        assert env.post(f"/api/v1/facts/{f['fact_id']}/confirm", json={"confirmed": True}).status_code == 200

    # Deterministic Evaluation -> BASIC
    ev = env.post("/api/v1/evaluations", json={"business_id": bid_a, "eval_date": "2026-12-17"}).json()
    assert ev["pathway_tier"] == "BASIC"
    assert ev["status"] == "APPLICABLE"

    # Mock Application + Checklist
    mock_app = env.get(f"/api/v1/businesses/{bid_a}/mock-application").json()
    assert mock_app["form_type"] == "FORM_A"
    assert mock_app["is_official_foscos_submission"] is False
    assert mock_app["mapped_fields"]["annual_turnover_inr"] == 8_000_000.0

    # Upload and verify all APPLICABLE documents -> clears DOCUMENT_GAP in Decision Pack
    applicable_docs = [d["doc_id"] for d in mock_app["document_checklist"] if d["requirement_applicability"] == "APPLICABLE"]
    for doc_id in applicable_docs:
        up = env.post(
            "/api/v1/documents",
            data={"business_id": bid_a, "doc_id": doc_id, "declared_ready": "true"},
            files={"file": (f"{doc_id}.pdf", b"%PDF-1.4 doc", "application/pdf")},
        ).json()
        assert up["document_status"] == "PROVIDED"
        ver = env.post(
            f"/api/v1/documents/{up['doc_record_id']}/verify",
            json={"business_id": bid_a, "decision": "VERIFIED", "reviewer": "qa_lead"},
        )
        assert ver.status_code == 200
        assert ver.json()["document_status"] == "VERIFIED"

    pack = env.post("/api/v1/decision-packs", json={"business_id": bid_a}).json()
    assert not any(g["gap_type"] == "DOCUMENT_GAP" for g in pack["evidence_gaps"])

    r_json = env.get(f"/api/v1/decision-packs/{pack['pack_id']}/export/json", params={"business_id": bid_a})
    r_pdf = env.get(f"/api/v1/decision-packs/{pack['pack_id']}/export/pdf", params={"business_id": bid_a})
    assert json.loads(r_json.content.decode("utf-8")) == pack
    assert "अन्नपूर्णा स्नैक्स" in _extract_pdf_unicode_text(r_pdf.content)

    # Cross-business isolation across decision packs and escalations
    assert env.get(f"/api/v1/decision-packs/{pack['pack_id']}", params={"business_id": bid_b}).status_code == 403
    esc = env.post(
        "/api/v1/escalations",
        json={"business_id": bid_a, "evaluation_id": ev["evaluation_id"], "trigger_type": "LOW_CONFIDENCE", "notes": "Check"},
    ).json()
    assert env.get(f"/api/v1/escalations/{esc['escalation_id']}", params={"business_id": bid_b}).status_code == 403


def test_non_destructive_sqlite_migration_preserves_older_database_rows(tmp_path) -> None:
    """Older SQLite DB missing Phase 12 Escalation columns and decision_packs migrates safely without data loss."""
    legacy_db_path = tmp_path / "legacy_phase11.db"
    conn = sqlite3.connect(legacy_db_path)
    conn.executescript(
        """
        CREATE TABLE business_profiles (
            profile_id VARCHAR(36) PRIMARY KEY,
            business_name TEXT NOT NULL,
            entity_type VARCHAR(32),
            operating_states JSON NOT NULL,
            primary_activity TEXT NOT NULL,
            preferred_lang VARCHAR(8) NOT NULL,
            created_at DATETIME NOT NULL,
            updated_at DATETIME NOT NULL
        );
        CREATE TABLE rule_versions (
            rule_version_id VARCHAR(64) PRIMARY KEY,
            rule_engine_version VARCHAR(32) NOT NULL,
            product_category_version VARCHAR(32) NOT NULL,
            effective_as_of DATE NOT NULL,
            changelog TEXT NOT NULL,
            created_at DATETIME NOT NULL
        );
        CREATE TABLE decisions (
            decision_id VARCHAR(36) PRIMARY KEY,
            profile_id VARCHAR(36) NOT NULL,
            rule_version_id VARCHAR(64) NOT NULL,
            pathway_tier VARCHAR(32) NOT NULL,
            status VARCHAR(20) NOT NULL,
            rule_engine_version VARCHAR(32) NOT NULL,
            effective_date_context DATE NOT NULL,
            fact_snapshot_json JSON NOT NULL,
            normalized_facts_hash VARCHAR(64) NOT NULL,
            source_versions_json JSON NOT NULL,
            individual_rule_versions_json JSON NOT NULL,
            evaluated_at DATETIME NOT NULL
        );
        CREATE TABLE escalations (
            escalation_id VARCHAR(36) PRIMARY KEY,
            profile_id VARCHAR(36) NOT NULL,
            decision_id VARCHAR(36) NOT NULL,
            trigger_type VARCHAR(32) NOT NULL,
            summary TEXT NOT NULL,
            conflicting_source_ids JSON,
            recommended_authority TEXT NOT NULL,
            created_at DATETIME NOT NULL
        );
        INSERT INTO business_profiles VALUES ('biz-1', 'Legacy Snacks', 'PROPRIETORSHIP', '["MH"]', 'packaged_snacks_manufacturing', 'hi', '2026-12-17T00:00:00', '2026-12-17T00:00:00');
        INSERT INTO rule_versions VALUES ('rv_2026_12_17', '1.0.0', '2026.1', '2026-12-17', 'legacy', '2026-12-17T00:00:00');
        INSERT INTO decisions VALUES ('dec-1', 'biz-1', 'rv_2026_12_17', 'ESCALATE', 'UNRESOLVED', '1.0.0', '2026-12-17', '{}', 'hash1', '{}', '{}', '2026-12-17T00:00:00');
        INSERT INTO escalations VALUES ('esc-1', 'biz-1', 'dec-1', 'CONFLICT', 'UQ-01 legacy conflict', '["SRC-01","SRC-02"]', 'FSSAI Authority', '2026-12-17T00:00:00');
        """
    )
    conn.commit()
    conn.close()

    eng = create_db_engine(f"sqlite:///{legacy_db_path}")
    TestSession = sessionmaker(bind=eng, autoflush=False, autocommit=False, expire_on_commit=False)
    with TestSession() as db:
        init_db_and_seed(eng, db)

        insp = inspect(eng)
        esc_cols = {c["name"] for c in insp.get_columns("escalations")}
        assert {"status", "assigned_reviewer", "resolution_notes", "resolution_evidence", "updated_at", "resolved_at"}.issubset(esc_cols)
        assert "decision_packs" in insp.get_table_names()

        esc = db.get(Escalation, "esc-1")
        assert esc is not None
        assert esc.status == "OPEN"
        assert esc.summary == "UQ-01 legacy conflict"
    eng.dispose()
