"""Phase 5.1 Regression Tests: Bounded Upload Reading, Size, MIME, Filename & Resource Release."""

import asyncio

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from backend.app.core.config import settings
from backend.app.core.uploads import UploadTooLargeError, read_upload_bounded, sanitize_filename
from backend.app.db.seed import init_db_and_seed
from backend.app.db.session import create_db_engine, get_db
from backend.app.main import create_app


class _SpyUploadFile:
    """Mock UploadFile that tracks bytes read and close() calls without buffering full oversized payloads."""

    def __init__(self, total_size: int) -> None:
        self.remaining = total_size
        self.bytes_read = 0
        self.closed = False

    async def read(self, size: int = -1) -> bytes:
        if self.remaining <= 0:
            return b""
        n = self.remaining if size < 0 else min(size, self.remaining)
        self.remaining -= n
        self.bytes_read += n
        return b"A" * n

    async def close(self) -> None:
        self.closed = True


@pytest.fixture()
def client_and_bid(tmp_path):
    eng = create_db_engine(f"sqlite:///{tmp_path / 'p51_test.db'}")
    TestSession = sessionmaker(bind=eng, autoflush=False, autocommit=False, expire_on_commit=False)
    with TestSession() as db:
        init_db_and_seed(eng, db)
    app = create_app()

    def override_db():
        with TestSession() as db:
            yield db

    app.dependency_overrides[get_db] = override_db
    with TestClient(app) as client:
        bid = client.post(
            "/api/v1/businesses",
            json={"business_name": "P51 Snacks", "operating_states": ["MH"], "preferred_lang": "en"},
        ).json()["business_id"]
        yield client, bid
    eng.dispose()


# --- 1. Bounded-Read Memory & Resource Release Tests ---

def test_bounded_reader_stops_at_max_plus_one_and_closes() -> None:
    spy = _SpyUploadFile(total_size=50 * 1024 * 1024)  # 50 MB virtual stream
    with pytest.raises(UploadTooLargeError):
        asyncio.run(read_upload_bounded(spy, max_bytes=1024, chunk_size=256))
    assert spy.bytes_read == 1025  # max_bytes + 1, NEVER 50 MB
    assert spy.closed is True


def test_bounded_reader_accepts_exact_limit_and_closes() -> None:
    spy = _SpyUploadFile(total_size=1024)
    data = asyncio.run(read_upload_bounded(spy, max_bytes=1024, chunk_size=256))
    assert len(data) == 1024
    assert spy.bytes_read == 1024
    assert spy.closed is True


# --- 2. HTTP Size Enforcement Tests ---

def test_empty_upload_rejected_422(client_and_bid) -> None:
    client, bid = client_and_bid
    r = client.post(
        "/api/v1/documents",
        data={"business_id": bid, "doc_id": "DOC-02", "declared_ready": "true"},
        files={"file": ("empty.pdf", b"", "application/pdf")},
    )
    assert r.status_code == 422
    assert r.json()["error_code"] == "EMPTY_FILE"


def test_valid_upload_below_limit_accepted(client_and_bid) -> None:
    client, bid = client_and_bid
    r = client.post(
        "/api/v1/documents",
        data={"business_id": bid, "doc_id": "DOC-02", "declared_ready": "true"},
        files={"file": ("id.pdf", b"%PDF-1.4 valid content", "application/pdf")},
    )
    assert r.status_code == 201
    assert r.json()["validity_status"] == "VALID"


def test_exact_limit_upload_accepted(client_and_bid) -> None:
    client, bid = client_and_bid
    max_b = settings.max_doc_upload_bytes
    payload = b"%PDF-1.4" + b"0" * (max_b - 8)
    assert len(payload) == max_b
    r = client.post(
        "/api/v1/documents",
        data={"business_id": bid, "doc_id": "DOC-02", "declared_ready": "true"},
        files={"file": ("exact.pdf", payload, "application/pdf")},
    )
    assert r.status_code == 201


def test_limit_plus_one_byte_rejected_413(client_and_bid) -> None:
    client, bid = client_and_bid
    max_b = settings.max_doc_upload_bytes
    payload = b"%PDF-1.4" + b"0" * (max_b + 1 - 8)
    assert len(payload) == max_b + 1
    r = client.post(
        "/api/v1/documents",
        data={"business_id": bid, "doc_id": "DOC-02", "declared_ready": "true"},
        files={"file": ("plus1.pdf", payload, "application/pdf")},
    )
    assert r.status_code == 413
    assert r.json()["error_code"] == "FILE_TOO_LARGE"


def test_significantly_oversized_doc_and_audio_rejected_413(client_and_bid) -> None:
    client, bid = client_and_bid
    oversized_doc = b"%PDF-" + b"X" * (settings.max_doc_upload_bytes + 500_000)
    r_doc = client.post(
        "/api/v1/documents",
        data={"business_id": bid, "doc_id": "DOC-02", "declared_ready": "true"},
        files={"file": ("huge.pdf", oversized_doc, "application/pdf")},
    )
    assert r_doc.status_code == 413

    oversized_audio = b"RIFF" + b"0" * (settings.max_audio_upload_bytes + 1)
    r_aud = client.post(
        "/api/v1/language/transcribe",
        data={"business_id": bid, "lang": "hi"},
        files={"audio": ("huge.wav", oversized_audio, "audio/wav")},
    )
    assert r_aud.status_code == 413
    assert r_aud.json()["error_code"] == "PAYLOAD_TOO_LARGE"


# --- 3. MIME & File Signature Validation Tests ---

@pytest.mark.parametrize(
    ("fname", "payload", "mime", "expected_status", "expected_err"),
    [
        ("ok.png", b"\x89PNG\r\n\x1a\npngdata", "image/png", 201, None),
        ("no_mime.pdf", b"%PDF-1.4", "", 422, "UNSUPPORTED_MEDIA_TYPE"),
        ("bad_mime.txt", b"hello", "text/plain", 422, "UNSUPPORTED_MEDIA_TYPE"),
        ("spoof.pdf", b"NOT_A_PDF_HEADER", "application/pdf", 422, "MAGIC_BYTE_MISMATCH"),
        ("mismatch.png", b"%PDF-1.4", "image/png", 422, "MAGIC_BYTE_MISMATCH"),
    ],
)
def test_mime_and_signature_matrix(client_and_bid, fname, payload, mime, expected_status, expected_err) -> None:
    client, bid = client_and_bid
    r = client.post(
        "/api/v1/documents",
        data={"business_id": bid, "doc_id": "DOC-02", "declared_ready": "true"},
        files={"file": (fname, payload, mime)},
    )
    assert r.status_code == expected_status
    if expected_err:
        assert r.json()["error_code"] == expected_err


# --- 4. Filename Security & Request Handling Tests ---

def test_filename_sanitization_posix_windows_and_empty() -> None:
    assert sanitize_filename("water_report.pdf") == "water_report.pdf"
    assert sanitize_filename("../../etc/passwd") == "passwd"
    assert sanitize_filename("..\\..\\Windows\\System32\\evil.pdf") == "evil.pdf"
    assert sanitize_filename("..") is None
    assert sanitize_filename("") is None
    assert sanitize_filename(None) is None


def test_missing_required_form_fields_returns_422(client_and_bid) -> None:
    client, _ = client_and_bid
    r = client.post("/api/v1/documents", data={"doc_id": "DOC-02"})
    assert r.status_code == 422
    assert r.json()["error_code"] == "VALIDATION_ERROR"
