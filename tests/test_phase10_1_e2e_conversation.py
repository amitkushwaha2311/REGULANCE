"""Phase 10.1 tests: End-to-End Workflow, Multi-Turn Conversation Reliability, and 6-Language Regression."""

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from backend.app.core.config import settings
from backend.app.db.models import AuditEvent, UserConfirmation
from backend.app.db.seed import init_db_and_seed
from backend.app.db.session import create_db_engine, get_db
from backend.app.main import create_app
from tests.test_phase8_4_decision_pack_export import _extract_pdf_unicode_text


@pytest.fixture()
def env(tmp_path):
    eng = create_db_engine(f"sqlite:///{tmp_path / 'phase10_1_test.db'}")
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


@pytest.fixture()
def local_mock_ai4bharat_server():
    class _Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):  # noqa: A002
            return

        def do_POST(self):  # noqa: N802
            length = int(self.headers.get("Content-Length", "0"))
            self.rfile.read(length)
            if self.path == "/asr":
                resp = {"transcript": "मेरा सालाना टर्नओवर 80 लाख है और क्षमता 200 किलो प्रतिदिन है", "confidence": 0.94}
            elif self.path == "/nmt":
                resp = {"translated_text": "My annual turnover is 80 lakh and capacity is 200 kg/day"}
            else:
                self.send_response(404)
                self.end_headers()
                return
            raw = json.dumps(resp).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

    server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        host, port = server.server_address
        yield f"http://{host}:{port}"
    finally:
        server.shutdown()
        server.server_close()


def test_complete_audio_to_export_e2e_workflow(env, local_mock_ai4bharat_server: str, monkeypatch) -> None:
    """Audio -> Mocked AI4Bharat ASR -> NMT -> Extraction -> Confirmation -> Evaluation -> Decision Pack -> PDF/JSON."""
    client, _ = env
    monkeypatch.setattr(settings, "ai4bharat_asr_url", f"{local_mock_ai4bharat_server}/asr")
    monkeypatch.setattr(settings, "ai4bharat_nmt_url", f"{local_mock_ai4bharat_server}/nmt")

    bid = client.post(
        "/api/v1/businesses",
        json={
            "business_name": "अन्नपूर्णा स्नैक्स",
            "primary_activity": "packaged_snacks_manufacturing",
            "operating_states": ["MH"],
            "preferred_lang": "hi",
            "entity_type": "PROPRIETORSHIP",
        },
    ).json()["business_id"]

    # 1. Audio ASR
    r_asr = client.post(
        "/api/v1/language/transcribe",
        data={"business_id": bid, "lang": "hi"},
        files={"audio": ("utterance.wav", b"RIFF\x24\x00\x00\x00WAVEfmt ", "audio/wav")},
    )
    assert r_asr.status_code == 200
    asr = r_asr.json()
    assert asr["fallback_used"] is False
    assert asr["provider"] == "ai4bharat_asr"

    # 2. Transcript intake & candidate extraction (must stay unconfirmed)
    r_intake = client.post(
        "/api/v1/language/intake",
        json={
            "business_id": bid,
            "lang": "hi",
            "transcript": asr["raw_transcript"],
            "asr_confidence": asr["confidence"],
            "interaction_id": asr["interaction_id"],
        },
    )
    assert r_intake.status_code == 201
    intake = r_intake.json()
    assert intake["translation_provider"] == "ai4bharat_nmt"
    assert all(f["user_confirmed"] is False for f in intake["candidate_facts"])

    # Unconfirmed drafts must NOT enter evaluation
    r_pre_eval = client.post("/api/v1/evaluations", json={"business_id": bid, "eval_date": "2026-12-17"})
    assert r_pre_eval.json()["pathway_tier"] == "NEEDS_CLARIFICATION"

    # 3. Explicit user confirmation + remaining required facts
    for draft in intake["candidate_facts"]:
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

    # 4. Deterministic evaluation -> STATE (200 kg/day > 100 kg/day Basic cap)
    r_eval = client.post("/api/v1/evaluations", json={"business_id": bid, "eval_date": "2026-12-17"})
    assert r_eval.status_code == 200
    ev = r_eval.json()
    assert ev["pathway_tier"] == "STATE"
    assert ev["status"] == "APPLICABLE"

    # 5. Decision Pack + JSON & PDF export consistency
    r_pack = client.post("/api/v1/decision-packs", json={"business_id": bid})
    assert r_pack.status_code == 201
    pack = r_pack.json()
    confirmed_by_key = {f["fact_key"]: f for f in pack["facts_summary"]["confirmed_facts"]}
    assert confirmed_by_key["annual_turnover_inr"]["provenance"]["original_lang"] == "hi"
    assert confirmed_by_key["annual_turnover_inr"]["provenance"]["raw_transcript"] == asr["raw_transcript"]
    assert confirmed_by_key["annual_turnover_inr"]["provenance"]["translated_en"] == intake["translated_en"]

    r_json = client.get(f"/api/v1/decision-packs/{pack['pack_id']}/export/json", params={"business_id": bid})
    r_pdf = client.get(f"/api/v1/decision-packs/{pack['pack_id']}/export/pdf", params={"business_id": bid})
    assert r_json.status_code == 200
    assert r_pdf.status_code == 200
    assert json.loads(r_json.content.decode("utf-8")) == pack
    pdf_text = _extract_pdf_unicode_text(r_pdf.content)
    assert pack["pack_id"] in pdf_text
    assert pack["pack_sha256"] in pdf_text
    assert "अन्नपूर्णा स्नैक्स" in pdf_text


def test_multiturn_conversation_ambiguous_correction_dedup_and_staleness(env) -> None:
    """Multi-turn conversation: ambiguous turn -> draft dedup -> confirm -> idempotent confirm -> correct -> stale -> re-eval."""
    client, TestSession = env
    bid = client.post(
        "/api/v1/businesses",
        json={"business_name": "Kesar Namkeen", "operating_states": ["GJ"], "preferred_lang": "gu", "entity_type": "PROPRIETORSHIP"},
    ).json()["business_id"]

    # Turn 1: Ambiguous answer -> zero guesses, triggers clarification on eval
    r_t1 = client.post(
        "/api/v1/language/intake",
        json={"business_id": bid, "lang": "gu", "transcript": "રોજનું 1500 or 2500 kg જેવું બને છે"},
    )
    assert r_t1.status_code == 201
    assert r_t1.json()["candidate_facts"] == []

    # Turn 2: User states turnover 80 lakh (unconfirmed draft)
    r_t2 = client.post(
        "/api/v1/language/intake",
        json={"business_id": bid, "lang": "gu", "transcript": "મારું ટર્નઓવર 80 લાખ છે"},
    )
    assert r_t2.status_code == 201

    # Turn 3: User updates unconfirmed turnover to 1.2 crore before confirming -> older unconfirmed draft deactivated
    r_t3 = client.post(
        "/api/v1/language/intake",
        json={"business_id": bid, "lang": "gu", "transcript": "મારું ટર્નઓવર 1.2 કરોડ અને રોજની ક્ષમતા 60 કિલો છે"},
    )
    assert r_t3.status_code == 201
    biz_mid = client.get(f"/api/v1/businesses/{bid}").json()
    unconfirmed_turnovers = [f for f in biz_mid["unconfirmed_facts"] if f["fact_key"] == "annual_turnover_inr"]
    assert len(unconfirmed_turnovers) == 1
    assert unconfirmed_turnovers[0]["value"] == 12_000_000.0

    # Confirm drafts; test duplicate confirmation prevention (idempotency)
    t3_by_key = {f["fact_key"]: f for f in r_t3.json()["candidate_facts"]}
    turnover_fid = t3_by_key["annual_turnover_inr"]["fact_id"]
    cap_fid = t3_by_key["daily_capacity_kg"]["fact_id"]
    assert client.post(f"/api/v1/facts/{turnover_fid}/confirm", json={"confirmed": True}).status_code == 200
    assert client.post(f"/api/v1/facts/{turnover_fid}/confirm", json={"confirmed": True}).status_code == 200
    assert client.post(f"/api/v1/facts/{cap_fid}/confirm", json={"confirmed": True}).status_code == 200

    with TestSession() as db:
        confs = db.scalars(select(UserConfirmation).where(UserConfirmation.fact_id == turnover_fid)).all()
        audits = db.scalars(
            select(AuditEvent).where(
                AuditEvent.profile_id == bid,
                AuditEvent.event_type == "FACT_CONFIRMED",
            )
        ).all()
        assert len(confs) == 1
        assert len([a for a in audits if a.payload_masked.get("fact_id") == turnover_fid]) == 1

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

    # Eval 1 -> BASIC (1.2 Cr <= 1.5 Cr and 60 kg <= 100 kg)
    ev1 = client.post("/api/v1/evaluations", json={"business_id": bid, "eval_date": "2026-12-17"}).json()
    assert ev1["pathway_tier"] == "BASIC"

    # Turn 4: User corrects capacity to 2500 kg/day -> triggers UQ-01 conflict & marks Eval 1 pack stale
    r_corr = client.post(
        f"/api/v1/facts/{cap_fid}/correct",
        json={"corrected_value": 2500.0, "unit": "kg/day", "reason": "Corrected plant capacity"},
    )
    assert r_corr.status_code == 200
    stale_pack = client.post("/api/v1/decision-packs", json={"business_id": bid, "evaluation_id": ev1["evaluation_id"]}).json()
    assert stale_pack["evaluation"]["is_stale"] is True

    # Re-evaluate -> UQ-01 ESCALATE / UNRESOLVED preserved with previous_value provenance
    ev2 = client.post("/api/v1/evaluations", json={"business_id": bid, "eval_date": "2026-12-17"}).json()
    assert ev2["pathway_tier"] == "ESCALATE"
    assert ev2["status"] == "UNRESOLVED"
    assert ev2["escalation"]["trigger_type"] == "CONFLICT"

    fresh_pack = client.post("/api/v1/decision-packs", json={"business_id": bid}).json()
    assert fresh_pack["evaluation"]["is_stale"] is False
    cap_prov = {f["fact_key"]: f["provenance"] for f in fresh_pack["facts_summary"]["confirmed_facts"]}["daily_capacity_kg"]
    assert cap_prov["confirmation_action"] == "CORRECT"
    assert cap_prov["previous_value"] == 60.0
    assert cap_prov["original_lang"] == "gu"


@pytest.mark.parametrize(
    ("lang", "biz_name", "transcript", "expected_key", "expected_val"),
    [
        ("hi", "अन्नपूर्णा स्नैक्स", "मेरा सालाना टर्नओवर 80 लाख है", "annual_turnover_inr", 8_000_000.0),
        ("gu", "અન્નપૂર્ણા નાસ્તા", "મારું ટર્નઓવર 40 લાખ છે", "annual_turnover_inr", 4_000_000.0),
        ("en", "Annapurna Snacks", "Our turnover is 50 lakh", "annual_turnover_inr", 5_000_000.0),
        ("mr", "अन्नपूर्णा चिवडा", "माझा व्यवसाय 60 लाख टर्नओव्हर", "annual_turnover_inr", 6_000_000.0),
        ("bn", "অন্নপূর্ণা স্ন্যাকস", "আমাদের বার্ষিক টার্নওভার 30 লক্ষ", "annual_turnover_inr", 3_000_000.0),
        ("ta", "அன்னபூர்ணா தின்பண்டம்", "எங்கள் ஆண்டு வருமானம் 25 லட்சம்", "annual_turnover_inr", 2_500_000.0),
    ],
)
def test_six_language_unicode_provenance_and_honest_fallback(
    env, lang: str, biz_name: str, transcript: str, expected_key: str, expected_val: float
) -> None:
    """Verify all 6 languages preserve Unicode, honest offline fallback, decision pack provenance, and PDF export."""
    client, _ = env
    bid = client.post(
        "/api/v1/businesses",
        json={"business_name": biz_name, "operating_states": ["MH"], "preferred_lang": lang, "entity_type": "PROPRIETORSHIP"},
    ).json()["business_id"]

    # Offline ASR fallback must remain honest (and English ASR reports UNSUPPORTED_PROVIDER_LANGUAGE)
    r_asr = client.post(
        "/api/v1/language/transcribe",
        data={"business_id": bid, "lang": lang},
        files={"audio": ("sample.wav", b"RIFF\x24\x00\x00\x00WAVEfmt ", "audio/wav")},
    )
    assert r_asr.status_code == 200
    assert r_asr.json()["fallback_used"] is True
    assert r_asr.json()["raw_transcript"] == ""
    if lang == "en":
        assert r_asr.json()["provider_error"] == "UNSUPPORTED_PROVIDER_LANGUAGE"

    r_in = client.post(
        "/api/v1/language/intake",
        json={"business_id": bid, "lang": lang, "transcript": transcript},
    )
    assert r_in.status_code == 201
    draft = {f["fact_key"]: f for f in r_in.json()["candidate_facts"]}[expected_key]
    assert draft["value"] == expected_val
    assert client.post(f"/api/v1/facts/{draft['fact_id']}/confirm", json={"confirmed": True}).status_code == 200

    client.post("/api/v1/evaluations", json={"business_id": bid, "eval_date": "2026-12-17"})
    pack = client.post("/api/v1/decision-packs", json={"business_id": bid}).json()
    assert pack["business_profile"]["preferred_lang"] == lang
    prov = {f["fact_key"]: f["provenance"] for f in pack["facts_summary"]["confirmed_facts"]}[expected_key]
    assert prov["original_lang"] == lang
    assert prov["raw_transcript"] == transcript

    r_pdf = client.get(f"/api/v1/decision-packs/{pack['pack_id']}/export/pdf", params={"business_id": bid})
    assert r_pdf.status_code == 200
    assert biz_name in _extract_pdf_unicode_text(r_pdf.content)


def test_cross_business_isolation_across_intake_facts_and_packs(env) -> None:
    client, _ = env
    bid_a = client.post(
        "/api/v1/businesses",
        json={"business_name": "Owner A", "operating_states": ["MH"], "preferred_lang": "en"},
    ).json()["business_id"]
    bid_b = client.post(
        "/api/v1/businesses",
        json={"business_name": "Owner B", "operating_states": ["GJ"], "preferred_lang": "gu"},
    ).json()["business_id"]

    inter_a = client.post(
        "/api/v1/language/intake",
        json={"business_id": bid_a, "lang": "en", "transcript": "Our turnover is 50 lakh"},
    ).json()["interaction_id"]

    assert (
        client.post(
            "/api/v1/language/intake",
            json={"business_id": bid_b, "lang": "gu", "transcript": "મારું ટર્નઓવર 40 લાખ છે", "interaction_id": inter_a},
        ).status_code
        == 404
    )
    assert client.post("/api/v1/evaluations", json={"business_id": bid_a, "eval_date": "2026-12-17"}).status_code == 200
    pack_a = client.post("/api/v1/decision-packs", json={"business_id": bid_a}).json()
    assert client.get(f"/api/v1/decision-packs/{pack_a['pack_id']}", params={"business_id": bid_b}).status_code == 403
