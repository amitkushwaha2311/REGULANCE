"""Phase 9.3 tests: AI4Bharat provider readiness, config validation, bounded responses, and local mock HTTP server integration."""

import base64
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from backend.app.core.config import Settings, settings
from backend.app.db.seed import init_db_and_seed
from backend.app.db.session import create_db_engine, get_db
from backend.app.language.providers import (
    AI4BharatASRProvider,
    AI4BharatTranslationProvider,
    AI4BharatTTSProvider,
)
from backend.app.main import create_app


@pytest.fixture()
def env(tmp_path):
    eng = create_db_engine(f"sqlite:///{tmp_path / 'phase9_3_test.db'}")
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


@pytest.fixture()
def local_mock_ai4bharat_server():
    """Spin up a local ThreadingHTTPServer simulating AI4Bharat ASR, NMT, and TTS endpoints."""

    class _Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):  # noqa: A002
            return

        def do_GET(self):  # noqa: N802
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"status":"ok"}')

        def do_POST(self):  # noqa: N802
            length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            if self.path == "/asr":
                resp = {"transcript": f"[{body['language']}] मेरा टर्नओवर 80 लाख है", "confidence": 0.91}
            elif self.path == "/nmt":
                resp = {"translated_text": "My annual turnover is 80 lakh"}
            elif self.path == "/tts":
                resp = {"audio_base64": base64.b64encode(b"RIFF\x00\x00\x00\x00WAVEfmt ").decode("ascii")}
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


def test_settings_provider_endpoint_validation() -> None:
    # Blank endpoints are valid (fallback-only mode)
    s_ok = Settings(ai4bharat_asr_url="", ai4bharat_nmt_url="", ai4bharat_tts_url="")
    assert s_ok.ai4bharat_timeout_seconds == 5.0

    with pytest.raises(ValueError, match="http:// or https://"):
        Settings(ai4bharat_asr_url="ftp://example.com/asr")

    with pytest.raises(ValueError, match="embed credentials"):
        Settings(ai4bharat_nmt_url="https://user:pass@example.com/nmt")

    with pytest.raises(ValueError, match="query parameters"):
        Settings(ai4bharat_tts_url="https://example.com/tts?token=abc")

    with pytest.raises(ValueError, match="AI4BHARAT_TIMEOUT_SECONDS"):
        Settings(ai4bharat_timeout_seconds=0.01)

    with pytest.raises(ValueError, match="AI4BHARAT_MAX_RESPONSE_BYTES"):
        Settings(ai4bharat_max_response_bytes=128)

    with pytest.raises(ValueError, match="Production requires HTTPS"):
        Settings(
            app_env="production",
            database_url="sqlite:///./prod.db",
            sqlite_persistent_mode=True,
            allowed_origins=["https://regulens.example.com"],
            ai4bharat_asr_url="http://asr.example.com/asr",
        )


def test_bounded_response_and_strict_contract_validation() -> None:
    oversized_client = httpx.Client(
        transport=httpx.MockTransport(
            lambda _req: httpx.Response(200, json={"transcript": "x" * 5000, "confidence": 0.9})
        )
    )
    res_big = AI4BharatASRProvider(
        endpoint_url="https://example.test/asr",
        max_response_bytes=1024,
        http_client=oversized_client,
    ).transcribe(b"RIFF\x00\x00\x00\x00WAVEfmt ", "hi")
    assert res_big["fallback_used"] is True
    assert res_big["provider_error"] == "RESPONSE_TOO_LARGE"

    bool_conf_client = httpx.Client(
        transport=httpx.MockTransport(
            lambda _req: httpx.Response(200, json={"transcript": "नमस्ते", "confidence": True})
        )
    )
    res_bool = AI4BharatASRProvider(
        endpoint_url="https://example.test/asr",
        http_client=bool_conf_client,
    ).transcribe(b"RIFF\x00\x00\x00\x00WAVEfmt ", "hi")
    assert res_bool["fallback_used"] is True
    assert res_bool["provider_error"] == "PROVIDER_UNAVAILABLE"

    bad_b64_client = httpx.Client(
        transport=httpx.MockTransport(
            lambda _req: httpx.Response(200, json={"audio_base64": "not!valid!base64!!!"})
        )
    )
    res_tts = AI4BharatTTSProvider(
        endpoint_url="https://example.test/tts",
        http_client=bad_b64_client,
    ).synthesize("नमस्ते", "hi")
    assert res_tts["tts_available"] is False
    assert res_tts["fallback_used"] is True
    assert res_tts["provider_error"] == "PROVIDER_UNAVAILABLE"

    oversized_input = AI4BharatTranslationProvider(
        endpoint_url="https://example.test/nmt",
    ).translate("a" * 10_001, "hi", "en")
    assert oversized_input["fallback_used"] is True
    assert oversized_input["provider_error"] == "INPUT_TOO_LARGE"


def test_readiness_diagnostics_fallback_mode_and_token_redaction(env: TestClient) -> None:
    r_ready = env.get("/health/ready")
    assert r_ready.status_code == 200
    assert r_ready.json()["checks"] == {"database": "ok", "corpus": "CORPUS_OK"}

    r_lang = env.get("/api/v1/language/readiness")
    assert r_lang.status_code == 200
    body = r_lang.json()
    assert body["mode"] == "text_only_fallback"
    assert body["token_configured"] is False
    assert body["providers"]["asr"]["configured"] is False
    assert body["providers"]["asr"]["supported_languages"] == ["bn", "gu", "hi", "mr", "ta"]


def test_local_mock_http_server_end_to_end_integration(env: TestClient, local_mock_ai4bharat_server: str, monkeypatch) -> None:
    base_url = local_mock_ai4bharat_server
    secret_tok = "super-secret-ai4bharat-token"
    monkeypatch.setattr(settings, "ai4bharat_asr_url", f"{base_url}/asr")
    monkeypatch.setattr(settings, "ai4bharat_nmt_url", f"{base_url}/nmt")
    monkeypatch.setattr(settings, "ai4bharat_tts_url", f"{base_url}/tts")
    monkeypatch.setattr(settings, "ai4bharat_api_token", secret_tok)

    # Probe readiness against local mock server and verify token is NEVER leaked
    r_lang_ready = env.get("/api/v1/language/readiness", params={"probe": "true"})
    assert r_lang_ready.status_code == 200
    ready_json = r_lang_ready.json()
    assert ready_json["mode"] == "configured"
    assert ready_json["token_configured"] is True
    assert secret_tok not in json.dumps(ready_json)
    for svc in ("asr", "nmt", "tts"):
        assert ready_json["providers"][svc]["reachable"] is True
        assert ready_json["providers"][svc]["status"] == "ready"

    # End-to-end business -> transcribe -> intake -> confirm -> evaluate
    bid = env.post(
        "/api/v1/businesses",
        json={"business_name": "Kesar Snacks", "operating_states": ["GJ"], "preferred_lang": "hi"},
    ).json()["business_id"]

    r_tr = env.post(
        "/api/v1/language/transcribe",
        data={"business_id": bid, "lang": "hi"},
        files={"audio": ("voice.wav", b"RIFF\x24\x00\x00\x00WAVEfmt ", "audio/wav")},
    )
    assert r_tr.status_code == 200
    tr_body = r_tr.json()
    assert tr_body["fallback_used"] is False
    assert tr_body["provider"] == "ai4bharat_asr"
    assert "80 लाख" in tr_body["raw_transcript"]

    r_in = env.post(
        "/api/v1/language/intake",
        json={"business_id": bid, "lang": "hi", "transcript": tr_body["raw_transcript"], "interaction_id": tr_body["interaction_id"]},
    )
    assert r_in.status_code == 201
    in_body = r_in.json()
    assert in_body["translation_provider"] == "ai4bharat_nmt"
    assert in_body["translated_en"] == "My annual turnover is 80 lakh"
    assert in_body["candidate_facts"][0]["user_confirmed"] is False

    r_tts = env.post("/api/v1/language/synthesize", json={"text": "फॉर्म B आवश्यक है", "lang": "hi"})
    assert r_tts.status_code == 200
    assert r_tts.json()["tts_available"] is True
    assert r_tts.json()["provider"] == "ai4bharat_tts"
