"""Backend Voice & Conversational Fact Pipeline tests (6 languages, draft persistence, confirmation, provider fallback, audio security)."""

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from backend.app.core.config import settings
from backend.app.db.models import AuditEvent, BusinessFact, LanguageInteraction
from backend.app.db.seed import init_db_and_seed
from backend.app.db.session import create_db_engine, get_db
from backend.app.language.providers import (
    AI4BharatASRProvider,
    AI4BharatTranslationProvider,
    AI4BharatTTSProvider,
)
from backend.app.language.service import extract_candidate_facts_from_text
from backend.app.main import create_app


@pytest.fixture()
def env(tmp_path):
    eng = create_db_engine(f"sqlite:///{tmp_path / 'voice_pipeline_test.db'}")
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


def _create_business(client: TestClient, preferred_lang: str = "hi") -> str:
    r = client.post(
        "/api/v1/businesses",
        json={
            "business_name": "Swad Snacks",
            "primary_activity": "packaged_snacks_manufacturing",
            "operating_states": ["MH"],
            "preferred_lang": preferred_lang,
            "entity_type": "PROPRIETORSHIP",
        },
    )
    assert r.status_code == 201
    return r.json()["business_id"]


@pytest.mark.parametrize(
    ("lang", "transcript", "expected_key", "expected_val", "expected_unit"),
    [
        ("hi", "मेरा सालाना टर्नओवर 80 लाख है और क्षमता 200 किलो प्रतिदिन है", "annual_turnover_inr", 8_000_000.0, "INR"),
        ("gu", "મારું ટર્નઓવર 1.5 કરોડ અને રોજની ક્ષમતા 300 કિલો છે", "daily_capacity_kg", 300.0, "kg/day"),
        ("en", "Our turnover is 2.5 crore and capacity is 2.5 mt per day", "daily_capacity_kg", 2500.0, "kg/day"),
        ("mr", "माझा व्यवसाय 50 लाख टर्नओव्हर आणि Amazon वर विकतो", "marketplace_seller", True, None),
        ("bn", "আমাদের বার্ষিক টার্নওভার 40 লক্ষ এবং ক্ষমতা 150 কেজি", "annual_turnover_inr", 4_000_000.0, "INR"),
        ("ta", "எங்கள் ஆண்டு வருமானம் 30 லட்சம் மற்றும் 100 கிலோ திறன்", "daily_capacity_kg", 100.0, "kg/day"),
    ],
)
def test_intake_all_six_languages_and_unit_normalization(
    env, lang: str, transcript: str, expected_key: str, expected_val, expected_unit
) -> None:
    client, TestSession = env
    bid = _create_business(client, preferred_lang=lang)
    r = client.post(
        "/api/v1/language/intake",
        json={"business_id": bid, "lang": lang, "transcript": transcript},
    )
    assert r.status_code == 201
    body = r.json()
    assert body["original_lang"] == lang
    assert body["raw_transcript"] == transcript
    assert body["requires_confirmation"] is True
    assert body["low_confidence"] is False

    by_key = {f["fact_key"]: f for f in body["candidate_facts"]}
    assert expected_key in by_key
    assert by_key[expected_key]["value"] == expected_val
    assert by_key[expected_key]["unit"] == expected_unit
    assert by_key[expected_key]["user_confirmed"] is False
    assert by_key[expected_key]["interaction_id"] == body["interaction_id"]

    # Verify DB persistence and audit log privacy (no raw transcript in audit payload)
    with TestSession() as db:
        inter = db.get(LanguageInteraction, body["interaction_id"])
        assert inter is not None
        assert inter.original_lang == lang
        assert inter.raw_transcript == transcript
        audits = db.scalars(
            select(AuditEvent).where(
                AuditEvent.profile_id == bid,
                AuditEvent.event_type == "TRANSCRIPT_INTAKE_PROCESSED",
            )
        ).all()
        assert len(audits) == 1
        assert transcript not in str(audits[0].payload_masked)


@pytest.mark.parametrize(
    "ambiguous_text",
    [
        "રોજનું 1500 or 2500 kg જેવું બને છે",
        "Turnover is 10 to 15 lakh per year",
        "Capacity is 500-1000 kg/day",
        "Production 500/1000 kg",
        "मेरा टर्नओवर 10 या 15 लाख है",
    ],
)
def test_ambiguous_numbers_never_guessed(env, ambiguous_text: str) -> None:
    assert extract_candidate_facts_from_text(ambiguous_text) == []
    client, _ = env
    bid = _create_business(client)
    r = client.post(
        "/api/v1/language/intake",
        json={"business_id": bid, "lang": "en", "transcript": ambiguous_text},
    )
    assert r.status_code == 201
    assert r.json()["candidate_facts"] == []


def test_unsupported_language_rejected_across_endpoints(env) -> None:
    client, _ = env
    bid = _create_business(client)

    r_intake = client.post(
        "/api/v1/language/intake",
        json={"business_id": bid, "lang": "fr", "transcript": "turnover 50 lakh"},
    )
    assert r_intake.status_code == 422
    assert r_intake.json()["error_code"] == "VALIDATION_ERROR"

    r_transcribe = client.post(
        "/api/v1/language/transcribe",
        data={"business_id": bid, "lang": "fr"},
        files={"audio": ("sample.wav", b"RIFF\x00\x00\x00\x00WAVEfmt ", "audio/wav")},
    )
    assert r_transcribe.status_code == 422
    assert r_transcribe.json()["error_code"] == "VALIDATION_ERROR"

    r_translate = client.post(
        "/api/v1/language/translate",
        json={"text": "Form B", "source_lang": "fr", "target_lang": "en"},
    )
    assert r_translate.status_code == 422
    assert r_translate.json()["error_code"] == "VALIDATION_ERROR"

    r_tts = client.post("/api/v1/language/synthesize", json={"text": "Hello", "lang": "fr"})
    assert r_tts.status_code == 422
    assert r_tts.json()["error_code"] == "VALIDATION_ERROR"


def test_low_confidence_flag_and_draft_persistence(env) -> None:
    client, TestSession = env
    bid = _create_business(client, preferred_lang="hi")
    r = client.post(
        "/api/v1/language/intake",
        json={
            "business_id": bid,
            "lang": "hi",
            "transcript": "मेरा टर्नओवर 60 लाख है",
            "asr_confidence": 0.45,
        },
    )
    assert r.status_code == 201
    body = r.json()
    assert body["low_confidence"] is True
    assert body["asr_confidence"] == 0.45
    assert len(body["candidate_facts"]) == 1
    assert body["candidate_facts"][0]["user_confirmed"] is False

    with TestSession() as db:
        fact = db.get(BusinessFact, body["candidate_facts"][0]["fact_id"])
        assert fact is not None
        assert fact.user_confirmed is False
        assert fact.interaction_id == body["interaction_id"]
        assert fact.confidence == 0.9


def test_unconfirmed_drafts_excluded_until_explicit_confirm_or_correct_and_uq01_preserved(env) -> None:
    client, _ = env
    bid = _create_business(client, preferred_lang="en")

    # Intake extracts annual_turnover_inr=12,000,000 and daily_capacity_kg=2500 (UQ-01 trigger once confirmed)
    r_intake = client.post(
        "/api/v1/language/intake",
        json={
            "business_id": bid,
            "lang": "en",
            "transcript": "Turnover is 1.2 crore and capacity is 2.5 mt per day",
        },
    )
    assert r_intake.status_code == 201
    drafts = {d["fact_key"]: d for d in r_intake.json()["candidate_facts"]}
    assert set(drafts.keys()) == {"annual_turnover_inr", "daily_capacity_kg"}

    # Confirm business profile inspection shows drafts only in unconfirmed_facts
    biz = client.get(f"/api/v1/businesses/{bid}").json()
    assert biz["confirmed_facts"] == []
    assert len(biz["unconfirmed_facts"]) == 2

    # Unconfirmed facts MUST NEVER enter regulatory evaluation
    r_eval_before = client.post("/api/v1/evaluations", json={"business_id": bid, "eval_date": "2026-12-17"})
    assert r_eval_before.status_code == 200
    assert r_eval_before.json()["pathway_tier"] == "NEEDS_CLARIFICATION"
    assert r_eval_before.json()["status"] == "UNRESOLVED"

    # Confirm turnover, correct capacity to 2500 kg, and add remaining required facts
    assert client.post(f"/api/v1/facts/{drafts['annual_turnover_inr']['fact_id']}/confirm", json={"confirmed": True}).status_code == 200
    r_corr = client.post(
        f"/api/v1/facts/{drafts['daily_capacity_kg']['fact_id']}/correct",
        json={"corrected_value": 2500.0, "unit": "kg/day", "reason": "Verified plant capacity"},
    )
    assert r_corr.status_code == 200
    assert r_corr.json()["user_confirmed"] is True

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

    # Evaluation now consumes confirmed facts and preserves UQ-01 fail-closed escalation
    r_eval_after = client.post("/api/v1/evaluations", json={"business_id": bid, "eval_date": "2026-12-17"})
    assert r_eval_after.status_code == 200
    ev = r_eval_after.json()
    assert ev["pathway_tier"] == "ESCALATE"
    assert ev["status"] == "UNRESOLVED"
    assert ev["escalation"]["trigger_type"] == "CONFLICT"


def test_provider_timeout_and_error_fallbacks() -> None:
    def _timeout_handler(_request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("Simulated AI4Bharat timeout")

    def _error_handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(503, json={"error": "Service Unavailable"})

    timeout_client = httpx.Client(transport=httpx.MockTransport(_timeout_handler))
    error_client = httpx.Client(transport=httpx.MockTransport(_error_handler))

    asr_timeout = AI4BharatASRProvider(
        endpoint_url="https://example.test/asr",
        api_token="tok",
        http_client=timeout_client,
    ).transcribe(b"RIFF\x00\x00\x00\x00WAVEfmt ", "hi")
    assert asr_timeout["fallback_used"] is True
    assert asr_timeout["raw_transcript"] == ""
    assert asr_timeout["provider_error"] == "PROVIDER_TIMEOUT"

    nmt_err = AI4BharatTranslationProvider(
        endpoint_url="https://example.test/nmt",
        api_token="tok",
        http_client=error_client,
    ).translate("मेरा टर्नओवर 80 लाख है", "hi", "en")
    assert nmt_err["fallback_used"] is True
    assert nmt_err["provider_error"] == "PROVIDER_UNAVAILABLE"
    assert nmt_err["translated_text"] == "मेरा टर्नओवर 80 लाख है"

    tts_err = AI4BharatTTSProvider(
        endpoint_url="https://example.test/tts",
        api_token="tok",
        http_client=error_client,
    ).synthesize("Form B required", "hi")
    assert tts_err["tts_available"] is False
    assert tts_err["fallback_used"] is True
    assert tts_err["audio_base64"] is None
    assert tts_err["provider_error"] == "PROVIDER_UNAVAILABLE"


def test_ai4bharat_mock_success_and_english_asr_fallback() -> None:
    captured_headers: list[str] = []

    def _ok_handler(request: httpx.Request) -> httpx.Response:
        captured_headers.append(request.headers.get("authorization", ""))
        body = request.content.decode("utf-8")
        if "/asr" in str(request.url):
            assert '"language":"hi"' in body or '"language": "hi"' in body
            return httpx.Response(200, json={"transcript": "मेरा टर्नओवर 80 लाख है", "confidence": 0.93})
        if "/nmt" in str(request.url):
            return httpx.Response(200, json={"translated_text": "My turnover is 80 lakh"})
        return httpx.Response(200, json={"audio_base64": "UklGRg=="})

    ok_client = httpx.Client(transport=httpx.MockTransport(_ok_handler))

    asr_hi = AI4BharatASRProvider(
        endpoint_url="https://example.test/asr",
        api_token="secret-token",
        http_client=ok_client,
    ).transcribe(b"RIFF\x00\x00\x00\x00WAVEfmt ", "hi")
    assert asr_hi["fallback_used"] is False
    assert asr_hi["provider"] == "ai4bharat_asr"
    assert asr_hi["raw_transcript"] == "मेरा टर्नओवर 80 लाख है"
    assert asr_hi["confidence"] == 0.93

    # English ASR is NOT claimed by IndicConformer -> honest fallback even when endpoint URL is set
    asr_en = AI4BharatASRProvider(
        endpoint_url="https://example.test/asr",
        api_token="secret-token",
        http_client=ok_client,
    ).transcribe(b"RIFF\x00\x00\x00\x00WAVEfmt ", "en")
    assert asr_en["fallback_used"] is True
    assert asr_en["raw_transcript"] == ""
    assert asr_en["provider_error"] == "UNSUPPORTED_PROVIDER_LANGUAGE"

    nmt_ok = AI4BharatTranslationProvider(
        endpoint_url="https://example.test/nmt",
        api_token="secret-token",
        http_client=ok_client,
    ).translate("मेरा टर्नओवर 80 लाख है", "hi", "en")
    assert nmt_ok["fallback_used"] is False
    assert nmt_ok["provider"] == "ai4bharat_nmt"
    assert nmt_ok["translated_text"] == "My turnover is 80 lakh"

    tts_ok = AI4BharatTTSProvider(
        endpoint_url="https://example.test/tts",
        api_token="secret-token",
        http_client=ok_client,
    ).synthesize("फॉर्म B आवश्यक है", "hi")
    assert tts_ok["tts_available"] is True
    assert tts_ok["fallback_used"] is False
    assert tts_ok["provider"] == "ai4bharat_tts"
    assert tts_ok["audio_base64"] == "UklGRg=="
    assert all(h == "Bearer secret-token" for h in captured_headers)


def test_audio_upload_security_validation_and_privacy(env) -> None:
    client, TestSession = env
    bid = _create_business(client)

    # Empty audio -> 422 EMPTY_FILE
    r_empty = client.post(
        "/api/v1/language/transcribe",
        data={"business_id": bid, "lang": "hi"},
        files={"audio": ("empty.wav", b"", "audio/wav")},
    )
    assert r_empty.status_code == 422
    assert r_empty.json()["error_code"] == "EMPTY_FILE"

    # Unsupported MIME -> 422 UNSUPPORTED_MEDIA_TYPE
    r_mime = client.post(
        "/api/v1/language/transcribe",
        data={"business_id": bid, "lang": "hi"},
        files={"audio": ("script.txt", b"not audio", "text/plain")},
    )
    assert r_mime.status_code == 422
    assert r_mime.json()["error_code"] == "UNSUPPORTED_MEDIA_TYPE"

    # Spoofed WAV magic bytes -> 422 MAGIC_BYTE_MISMATCH
    r_magic = client.post(
        "/api/v1/language/transcribe",
        data={"business_id": bid, "lang": "hi"},
        files={"audio": ("fake.wav", b"%PDF-1.4 spoofed", "audio/wav")},
    )
    assert r_magic.status_code == 422
    assert r_magic.json()["error_code"] == "MAGIC_BYTE_MISMATCH"

    # Oversized (>10 MB) -> 413 PAYLOAD_TOO_LARGE
    oversized = b"RIFF\x00\x00\x00\x00WAVE" + b"0" * (settings.max_audio_upload_bytes - 11)
    assert len(oversized) == settings.max_audio_upload_bytes + 1
    r_big = client.post(
        "/api/v1/language/transcribe",
        data={"business_id": bid, "lang": "hi"},
        files={"audio": ("big.wav", oversized, "audio/wav")},
    )
    assert r_big.status_code == 413
    assert r_big.json()["error_code"] == "PAYLOAD_TOO_LARGE"

    # Valid WAV -> 200 honest fallback, audit logged without raw audio
    valid_wav = b"RIFF\x24\x00\x00\x00WAVEfmt "
    r_ok = client.post(
        "/api/v1/language/transcribe",
        data={"business_id": bid, "lang": "hi"},
        files={"audio": ("valid.wav", valid_wav, "audio/wav")},
    )
    assert r_ok.status_code == 200
    assert r_ok.json()["fallback_used"] is True
    with TestSession() as db:
        audits = db.scalars(
            select(AuditEvent).where(
                AuditEvent.profile_id == bid,
                AuditEvent.event_type == "AUDIO_TRANSCRIPTION_ATTEMPTED",
            )
        ).all()
        assert len(audits) == 1
        assert "RIFF" not in str(audits[0].payload_masked)


def test_malformed_and_unconfigured_provider_responses_fail_honestly() -> None:
    def _malformed_handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"unexpected": [None], "confidence": "bad"})

    malformed_client = httpx.Client(transport=httpx.MockTransport(_malformed_handler))

    asr_bad = AI4BharatASRProvider(
        endpoint_url="https://example.test/asr",
        api_token="tok",
        http_client=malformed_client,
    ).transcribe(b"RIFF\x00\x00\x00\x00WAVEfmt ", "hi")
    assert asr_bad["fallback_used"] is True
    assert asr_bad["raw_transcript"] == ""
    assert asr_bad["provider_error"] == "PROVIDER_UNAVAILABLE"

    nmt_bad = AI4BharatTranslationProvider(
        endpoint_url="https://example.test/nmt",
        api_token="tok",
        http_client=malformed_client,
    ).translate("Form B", "en", "hi")
    assert nmt_bad["fallback_used"] is True
    assert nmt_bad["provider_error"] == "PROVIDER_UNAVAILABLE"

    tts_bad = AI4BharatTTSProvider(
        endpoint_url="https://example.test/tts",
        api_token="tok",
        http_client=malformed_client,
    ).synthesize("Form B", "hi")
    assert tts_bad["tts_available"] is False
    assert tts_bad["fallback_used"] is True
    assert tts_bad["provider_error"] == "PROVIDER_UNAVAILABLE"

    asr_unconf = AI4BharatASRProvider(
        endpoint_url="",
        api_token="",
    ).transcribe(b"RIFF\x00\x00\x00\x00WAVEfmt ", "hi")
    assert asr_unconf["fallback_used"] is True
    assert asr_unconf["provider_error"] == "PROVIDER_NOT_CONFIGURED"


def test_interaction_ownership_and_correct_fact_deactivates_older_fact(env) -> None:
    client, _ = env
    bid_a = _create_business(client, preferred_lang="en")
    bid_b = _create_business(client, preferred_lang="hi")

    r_a = client.post(
        "/api/v1/language/intake",
        json={"business_id": bid_a, "lang": "en", "transcript": "Our turnover is 50 lakh"},
    )
    assert r_a.status_code == 201
    inter_a = r_a.json()["interaction_id"]
    first_fact_id = r_a.json()["candidate_facts"][0]["fact_id"]
    assert client.post(f"/api/v1/facts/{first_fact_id}/confirm", json={"confirmed": True}).status_code == 200

    # Cross-business interaction_id MUST be rejected with 404
    r_cross_intake = client.post(
        "/api/v1/language/intake",
        json={"business_id": bid_b, "lang": "hi", "transcript": "मेरा टर्नओवर 60 लाख है", "interaction_id": inter_a},
    )
    assert r_cross_intake.status_code == 404

    r_cross_facts = client.post(
        f"/api/v1/businesses/{bid_b}/facts",
        json={"interaction_id": inter_a, "facts": [{"fact_key": "annual_turnover_inr", "value": 6_000_000, "unit": "INR"}]},
    )
    assert r_cross_facts.status_code == 404

    # Correcting a new fact for bid_a deactivates the older active fact with the same fact_key
    r_a2 = client.post(
        "/api/v1/language/intake",
        json={"business_id": bid_a, "lang": "en", "transcript": "Our turnover is 70 lakh"},
    )
    second_fact_id = r_a2.json()["candidate_facts"][0]["fact_id"]
    assert client.post(
        f"/api/v1/facts/{second_fact_id}/correct",
        json={"corrected_value": 25_000_000.0, "unit": "INR", "reason": "Audited turnover"},
    ).status_code == 200

    biz_a = client.get(f"/api/v1/businesses/{bid_a}").json()
    turnover_facts = [f for f in biz_a["confirmed_facts"] if f["fact_key"] == "annual_turnover_inr"]
    assert len(turnover_facts) == 1
    assert turnover_facts[0]["fact_id"] == second_fact_id
    assert turnover_facts[0]["value"] == 25_000_000.0
