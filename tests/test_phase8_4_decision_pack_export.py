"""Phase 8.4 tests: Decision Pack PDF & JSON export, integrity verification, authorization, and version consistency."""

import json
import re
import zlib

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from backend.app.core.config import settings
from backend.app.db.models import AuditEvent, DecisionPack
from backend.app.db.seed import init_db_and_seed
from backend.app.db.session import create_db_engine, get_db
from backend.app.main import create_app


@pytest.fixture()
def env(tmp_path):
    eng = create_db_engine(f"sqlite:///{tmp_path / 'phase8_4_test.db'}")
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


def _extract_pdf_unicode_text(pdf_bytes: bytes) -> str:
    """Extract Unicode text from ReportLab PDF streams using embedded ToUnicode CMaps."""
    streams: list[bytes] = []
    for match in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", pdf_bytes, re.DOTALL):
        raw = match.group(1)
        try:
            streams.append(zlib.decompress(raw))
        except zlib.error:
            streams.append(raw)

    cid_to_char: dict[bytes, str] = {}
    for st in streams:
        text_st = st.decode("latin-1", errors="ignore")
        if "begincmap" not in text_st:
            continue
        for block in re.findall(r"beginbfchar(.*?)endbfchar", text_st, re.DOTALL):
            for src_hex, dst_hex in re.findall(r"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", block):
                cid_to_char[bytes.fromhex(src_hex)] = bytes.fromhex(dst_hex).decode("utf-16-be", errors="replace")
        for block in re.findall(r"beginbfrange(.*?)endbfrange", text_st, re.DOTALL):
            for start_hex, end_hex, dst_hex in re.findall(
                r"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", block
            ):
                start_i = int(start_hex, 16)
                end_i = int(end_hex, 16)
                dst_i = int(dst_hex, 16)
                width = len(start_hex) // 2
                for offset in range(end_i - start_i + 1):
                    cid_to_char[(start_i + offset).to_bytes(width, "big")] = chr(dst_i + offset)

    extracted_lines: list[str] = []
    for st in streams:
        if b"BT" not in st or b"Tf" not in st or b"Tj" not in st:
            continue
        for match in re.finditer(rb"\(((?:\\.|[^\\()])*)\)\s*Tj", st):
            raw_str = match.group(1)
            buf = bytearray()
            j = 0
            while j < len(raw_str):
                if raw_str[j : j + 1] == b"\\" and j + 1 < len(raw_str):
                    if j + 3 < len(raw_str) and all(48 <= b <= 55 for b in raw_str[j + 1 : j + 4]):
                        buf.append(int(raw_str[j + 1 : j + 4], 8))
                        j += 4
                        continue
                    esc = raw_str[j + 1 : j + 2]
                    buf.extend({b"n": b"\n", b"r": b"\r", b"t": b"\t"}.get(esc, esc))
                    j += 2
                else:
                    buf.extend(raw_str[j : j + 1])
                    j += 1
            if cid_to_char:
                extracted_lines.append("".join(cid_to_char.get(bytes([b]), chr(b)) for b in buf))
            else:
                extracted_lines.append(buf.decode("utf-8", errors="ignore"))
    return "\n".join(extracted_lines)


def _create_business_and_pack(client: TestClient, *, name: str = "Namkeen Co", turnover: float = 12_000_000, capacity: float = 2500):
    bid = client.post(
        "/api/v1/businesses",
        json={
            "business_name": name,
            "primary_activity": "packaged_snacks_manufacturing",
            "operating_states": ["GJ"],
            "preferred_lang": "gu",
            "entity_type": "PROPRIETORSHIP",
        },
    ).json()["business_id"]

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

    assert client.post("/api/v1/evaluations", json={"business_id": bid, "eval_date": "2026-12-17"}).status_code == 200
    r_pack = client.post("/api/v1/decision-packs", json={"business_id": bid})
    assert r_pack.status_code == 201
    return bid, r_pack.json()


def test_pdf_and_json_export_fidelity_and_version_consistency(env) -> None:
    client, TestSession = env
    bid, pack = _create_business_and_pack(client, turnover=12_000_000, capacity=2500)
    pack_id = pack["pack_id"]

    # Mutate business facts AFTER pack creation -> exports MUST NOT regenerate or alter the persisted pack
    extra = client.post(
        f"/api/v1/businesses/{bid}/facts",
        json={"facts": [{"fact_key": "annual_turnover_inr", "value": 30_000_000, "unit": "INR"}]},
    ).json()["facts"]
    assert client.post(f"/api/v1/facts/{extra[0]['fact_id']}/confirm", json={"confirmed": True}).status_code == 200

    r_json = client.get(f"/api/v1/decision-packs/{pack_id}/export/json", params={"business_id": bid})
    assert r_json.status_code == 200
    assert r_json.headers["content-type"].startswith("application/json")
    assert f'decision-pack-{pack_id}.json' in r_json.headers["content-disposition"]
    assert r_json.headers["x-pack-sha256"] == pack["pack_sha256"]
    assert r_json.headers["x-pack-version"] == pack["pack_version"]

    exported_json = json.loads(r_json.content.decode("utf-8"))
    assert exported_json == pack

    r_pdf = client.get(f"/api/v1/decision-packs/{pack_id}/export/pdf", params={"business_id": bid})
    assert r_pdf.status_code == 200
    assert r_pdf.headers["content-type"] == "application/pdf"
    assert f'decision-pack-{pack_id}.pdf' in r_pdf.headers["content-disposition"]
    assert r_pdf.headers["x-pack-sha256"] == pack["pack_sha256"]
    assert r_pdf.headers["x-pack-version"] == pack["pack_version"]

    pdf_bytes = r_pdf.content
    assert pdf_bytes.startswith(b"%PDF-1.4")
    assert b"xref" in pdf_bytes
    assert b"%%EOF" in pdf_bytes
    pdf_text = _extract_pdf_unicode_text(pdf_bytes)
    assert pack_id in pdf_text
    assert pack["pack_sha256"] in pdf_text
    assert pack["evaluation_id"] in pdf_text
    assert "NON-OFFICIAL EVIDENCE-BACKED DECISION PACK" in pdf_text
    assert "UNRESOLVED" in pdf_text
    assert "SRC-01" in pdf_text

    with TestSession() as db:
        exports = db.scalars(
            select(AuditEvent).where(
                AuditEvent.profile_id == bid,
                AuditEvent.event_type == "DECISION_PACK_EXPORTED",
            )
        ).all()
        assert {e.payload_masked["format"] for e in exports} == {"json", "pdf"}


def test_export_rejects_corrupted_pack_integrity(env) -> None:
    client, TestSession = env
    bid, pack = _create_business_and_pack(client, turnover=4_000_000, capacity=60)
    pack_id = pack["pack_id"]

    # Tamper with stored pack_json without updating pack_sha256
    with TestSession() as db:
        row = db.get(DecisionPack, pack_id)
        assert row is not None
        tampered = dict(row.pack_json)
        tampered["next_steps"] = ["Tampered step"]
        row.pack_json = tampered
        db.commit()

    for endpoint in (
        f"/api/v1/decision-packs/{pack_id}",
        f"/api/v1/decision-packs/{pack_id}/export/json",
        f"/api/v1/decision-packs/{pack_id}/export/pdf",
    ):
        r = client.get(endpoint, params={"business_id": bid})
        assert r.status_code == 409
        assert r.json()["error_code"] == "INTEGRITY_ERROR"


def test_export_authorization_and_missing_pack_errors(env) -> None:
    client, _ = env
    _, pack_a = _create_business_and_pack(client, name="Owner A", turnover=4_000_000, capacity=60)
    bid_b, _ = _create_business_and_pack(client, name="Owner B", turnover=4_000_000, capacity=60)
    pack_id = pack_a["pack_id"]

    # Cross-business export -> 403 FORBIDDEN
    for endpoint in (
        f"/api/v1/decision-packs/{pack_id}/export/json",
        f"/api/v1/decision-packs/{pack_id}/export/pdf",
    ):
        r_forbidden = client.get(endpoint, params={"business_id": bid_b})
        assert r_forbidden.status_code == 403
        assert r_forbidden.json()["error_code"] == "FORBIDDEN"

        r_not_found = client.get(endpoint.replace(pack_id, "missing-pack-id"), params={"business_id": bid_b})
        assert r_not_found.status_code == 404
        assert r_not_found.json()["error_code"] == "NOT_FOUND"

        r_missing_bid = client.get(endpoint)
        assert r_missing_bid.status_code == 422


def test_pdf_renders_all_six_languages_extractable(env) -> None:
    client, _ = env
    multilingual_samples = [
        ("en", "English Snacks Unit"),
        ("hi", "अन्नपूर्णा नमकीन उद्योग"),
        ("gu", "અન્નપૂર્णा નાસ્તા ગૃહ"),
        ("mr", "अन्नपूर्णा चिवडा केंद्र"),
        ("bn", "অন্নপূর্ণা স্ন্যাকস"),
        ("ta", "அன்னபூர்ணா தின்பண்டம்"),
    ]
    for lang, biz_name in multilingual_samples:
        bid = client.post(
            "/api/v1/businesses",
            json={
                "business_name": biz_name,
                "primary_activity": "packaged_snacks_manufacturing",
                "operating_states": ["MH"],
                "preferred_lang": lang,
                "entity_type": "PROPRIETORSHIP",
            },
        ).json()["business_id"]
        assert client.post("/api/v1/evaluations", json={"business_id": bid, "eval_date": "2026-12-17"}).status_code == 200
        pack = client.post("/api/v1/decision-packs", json={"business_id": bid}).json()

        r_pdf = client.get(f"/api/v1/decision-packs/{pack['pack_id']}/export/pdf", params={"business_id": bid})
        assert r_pdf.status_code == 200
        extracted = _extract_pdf_unicode_text(r_pdf.content)
        assert biz_name in extracted
        assert "?" not in extracted


def test_pdf_font_loading_failure_returns_503_never_question_marks(env, monkeypatch) -> None:
    client, _ = env
    bid, pack = _create_business_and_pack(client, name="अन्नपूर्णा", turnover=4_000_000, capacity=60)
    monkeypatch.setattr(settings, "pdf_unicode_font_path", "/nonexistent/missing-unicode-font.ttf")

    r_pdf = client.get(f"/api/v1/decision-packs/{pack['pack_id']}/export/pdf", params={"business_id": bid})
    assert r_pdf.status_code == 503
    assert r_pdf.json()["error_code"] == "PDF_FONT_UNAVAILABLE"
