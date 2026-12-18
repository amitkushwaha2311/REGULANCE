"""Phase 6 Operational Readiness Tests: Health, Config Hardening, Logging, and SQLite Backup/Restore."""

import json

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from backend.app.core.config import Settings
from backend.app.core.logging import format_structured_log
from backend.app.db.backup import backup_sqlite_db, restore_sqlite_db
from backend.app.db.models import BusinessProfile
from backend.app.db.seed import init_db_and_seed
from backend.app.db.session import create_db_engine, get_db
from backend.app.main import create_app


@pytest.fixture()
def client(tmp_path):
    eng = create_db_engine(f"sqlite:///{tmp_path / 'p6_test.db'}")
    TestSession = sessionmaker(bind=eng, autoflush=False, autocommit=False, expire_on_commit=False)
    with TestSession() as db:
        init_db_and_seed(eng, db)
    app = create_app()

    def override_db():
        with TestSession() as db:
            yield db

    app.dependency_overrides[get_db] = override_db
    with TestClient(app) as c:
        yield c
    eng.dispose()


def test_health_live_and_security_headers(client: TestClient) -> None:
    r = client.get("/health/live", headers={"X-Request-ID": "req-123"})
    assert r.status_code == 200
    assert r.json() == {"status": "alive"}
    assert r.headers["X-Request-ID"] == "req-123"
    assert r.headers["X-Content-Type-Options"] == "nosniff"
    assert r.headers["X-Frame-Options"] == "DENY"


def test_health_ready_ok(client: TestClient) -> None:
    r = client.get("/health/ready")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ready"
    assert body["checks"] == {"database": "ok", "corpus": "CORPUS_OK"}


def test_health_ready_fails_503_when_corpus_unavailable(client: TestClient, monkeypatch) -> None:
    monkeypatch.setattr("backend.app.main.verify_corpus_against_manifest", lambda: ("CORPUS_MISSING", None))
    r = client.get("/health/ready")
    assert r.status_code == 503
    assert r.json()["status"] == "not_ready"
    assert r.json()["checks"]["corpus"] == "CORPUS_MISSING"


def test_production_config_rejects_wildcard_cors_and_debug() -> None:
    with pytest.raises(ValueError, match="ALLOWED_ORIGINS"):
        Settings(app_env="production", allowed_origins=["*"])
    with pytest.raises(ValueError, match="DEBUG"):
        Settings(app_env="production", allowed_origins=["https://regulens.in"], log_level="DEBUG")
    ok = Settings(
        app_env="production",
        allowed_origins=["https://regulens.in"],
        log_level="INFO",
        database_url="postgresql://user:pass@db:5432/regulens",
    )
    assert ok.app_env == "production"


def test_structured_log_masks_pii() -> None:
    line = format_structured_log(
        severity="INFO",
        correlation_id="cid-1",
        route="/api/v1/businesses",
        method="POST",
        status_code=201,
        duration_ms=12.345,
        message="User 1234 5678 9012 / ABCDE1234F created",
    )
    parsed = json.loads(line)
    assert parsed["correlation_id"] == "cid-1"
    assert "1234 5678 9012" not in parsed["message"]
    assert "ABCDE1234F" not in parsed["message"]


def test_sqlite_online_backup_and_restore(tmp_path) -> None:
    src_db = tmp_path / "source.db"
    bak_db = tmp_path / "backups" / "backup.db"
    restored_db = tmp_path / "restored.db"

    eng = create_db_engine(f"sqlite:///{src_db}")
    Session = sessionmaker(bind=eng, expire_on_commit=False)
    with Session() as db:
        init_db_and_seed(eng, db)
        db.add(
            BusinessProfile(
                business_name="Backup Test Snacks",
                operating_states=["MH"],
                primary_activity="packaged_snacks_manufacturing",
                preferred_lang="en",
            )
        )
        db.commit()
    eng.dispose()

    assert backup_sqlite_db(src_db, bak_db) == "ok"
    assert restore_sqlite_db(bak_db, restored_db) == "restored"

    eng2 = create_db_engine(f"sqlite:///{restored_db}")
    Session2 = sessionmaker(bind=eng2, expire_on_commit=False)
    with Session2() as db2:
        rows = db2.query(BusinessProfile).all()
        assert len(rows) == 1
        assert rows[0].business_name == "Backup Test Snacks"
    eng2.dispose()
