"""Phase 6.1 Remediation Regression Tests (Nginx, Corpus Manifest, Proxy, Rate Limit, DB, Backup, Logging)."""

import json
import logging
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from backend.app.core.config import Settings
from backend.app.core.security import resolve_client_ip
from backend.app.corpus.loader import CORPUS_PATH, MANIFEST_PATH, verify_corpus_against_manifest
from backend.app.db.backup import backup_sqlite_db, restore_sqlite_db
from backend.app.db.models import BusinessProfile
from backend.app.db.seed import init_db_and_seed
from backend.app.db.session import create_db_engine, get_db
from backend.app.main import create_app


# --- 1. Nginx Directive Context Static Validation ---

def test_nginx_examples_place_limit_req_zone_in_http_only() -> None:
    main_conf = Path("deploy/nginx.conf.example").read_text(encoding="utf-8")
    site_lines = [
        line for line in Path("deploy/nginx_upload_limits.conf.example").read_text(encoding="utf-8").splitlines()
        if not line.lstrip().startswith("#")
    ]
    site_active = "\n".join(site_lines)
    assert "http {" in main_conf
    assert "limit_req_zone $binary_remote_addr zone=regulens_api:10m rate=60r/m;" in main_conf
    assert "limit_req_zone" not in site_active
    assert "limit_req zone=regulens_api" in site_active
    assert "client_max_body_size 11m;" in site_active


# --- 2. Trusted Corpus Manifest Verification ---

def test_corpus_manifest_passes_unmodified() -> None:
    status, data = verify_corpus_against_manifest()
    assert status == "CORPUS_OK"
    assert data is not None


def test_corpus_manifest_detects_one_byte_modification(tmp_path: Path) -> None:
    c_copy = tmp_path / "sources.json"
    c_copy.write_bytes(CORPUS_PATH.read_bytes() + b" ")
    status, data = verify_corpus_against_manifest(c_copy, MANIFEST_PATH)
    assert status == "CORPUS_HASH_MISMATCH"
    assert data is None


def test_corpus_manifest_detects_missing_corpus_and_invalid_manifest(tmp_path: Path) -> None:
    status_missing, _ = verify_corpus_against_manifest(tmp_path / "nope.json", MANIFEST_PATH)
    assert status_missing == "CORPUS_MISSING"

    bad_manifest = tmp_path / "bad_manifest.json"
    bad_manifest.write_text("{corrupt", encoding="utf-8")
    status_inv, _ = verify_corpus_against_manifest(CORPUS_PATH, bad_manifest)
    assert status_inv == "CORPUS_MANIFEST_INVALID"


def test_corpus_manifest_detects_unexpected_source(tmp_path: Path) -> None:
    data = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))
    data["sources"].append(dict(data["sources"][0], source_id="SRC-UNEXPECTED"))
    c_mod = tmp_path / "extra.json"
    c_mod.write_text(json.dumps(data), encoding="utf-8")
    status, _ = verify_corpus_against_manifest(c_mod, MANIFEST_PATH)
    assert status == "CORPUS_HASH_MISMATCH"


def test_health_ready_returns_503_on_corpus_hash_mismatch(tmp_path: Path, monkeypatch) -> None:
    eng = create_db_engine(f"sqlite:///{tmp_path / 'h.db'}")
    TS = sessionmaker(bind=eng, expire_on_commit=False)
    with TS() as db:
        init_db_and_seed(eng, db)
    app = create_app()
    app.dependency_overrides[get_db] = lambda: TS()
    monkeypatch.setattr("backend.app.main.verify_corpus_against_manifest", lambda: ("CORPUS_HASH_MISMATCH", None))
    with TestClient(app) as c:
        r = c.get("/health/ready")
        assert r.status_code == 503
        assert r.json()["checks"]["corpus"] == "CORPUS_HASH_MISMATCH"
    eng.dispose()


# --- 3. Trusted Proxy & Rate Limiting ---

def test_trusted_proxy_accepted_and_untrusted_spoof_ignored() -> None:
    ip_trusted, spoof_t = resolve_client_ip("10.0.0.5", "203.0.113.9, 10.0.0.5", ["10.0.0.0/8"])
    assert ip_trusted == "203.0.113.9" and spoof_t is False

    ip_untrusted, spoof_u = resolve_client_ip("198.51.100.7", "1.2.3.4", ["10.0.0.0/8"])
    assert ip_untrusted == "198.51.100.7" and spoof_u is True


def test_rate_limit_enforced_with_429_and_retry_after(tmp_path: Path) -> None:
    eng = create_db_engine(f"sqlite:///{tmp_path / 'rl.db'}")
    TS = sessionmaker(bind=eng, expire_on_commit=False)
    with TS() as db:
        init_db_and_seed(eng, db)
    app = create_app(rate_limit_rpm=2, trusted_proxy_hosts=[])
    app.dependency_overrides[get_db] = lambda: TS()
    with TestClient(app) as c:
        assert c.get("/api/v1/sources").status_code == 200
        assert c.get("/api/v1/sources").status_code == 200
        r3 = c.get("/api/v1/sources")
        assert r3.status_code == 429
        assert "Retry-After" in r3.headers
        assert r3.json()["error_code"] == "RATE_LIMIT_EXCEEDED"
    eng.dispose()


# --- 4. Production DB Safety & Config Validation ---

def test_production_rejects_ephemeral_sqlite_and_invalid_proxy_or_rate() -> None:
    with pytest.raises(ValueError, match="SQLITE_PERSISTENT_MODE"):
        Settings(app_env="production", allowed_origins=["https://regulens.in"], database_url="sqlite:///./regulens.db")
    with pytest.raises(ValueError, match="in-memory SQLite"):
        Settings(app_env="production", allowed_origins=["https://regulens.in"], database_url="sqlite:///:memory:", sqlite_persistent_mode=True)
    with pytest.raises(ValueError, match="TRUSTED_PROXY_HOSTS"):
        Settings(trusted_proxy_hosts=["not-an-ip"])
    with pytest.raises(ValueError, match="RATE_LIMIT_RPM"):
        Settings(rate_limit_rpm=0)

    ok_pg = Settings(app_env="production", allowed_origins=["https://regulens.in"], database_url="postgresql://user:pass@db:5432/regulens")
    assert ok_pg.app_env == "production"


# --- 5. Safe SQLite Backup & Failure-Safe Restore ---

def test_restore_over_existing_and_preserves_original_on_failure(tmp_path: Path) -> None:
    orig_db = tmp_path / "active.db"
    bak_db = tmp_path / "bak.db"

    eng = create_db_engine(f"sqlite:///{orig_db}")
    S = sessionmaker(bind=eng, expire_on_commit=False)
    with S() as db:
        init_db_and_seed(eng, db)
        db.add(BusinessProfile(business_name="Original Biz", operating_states=["MH"], primary_activity="mfg", preferred_lang="en"))
        db.commit()
    eng.dispose()

    assert backup_sqlite_db(orig_db, bak_db) == "ok"

    # Mutate active DB
    eng2 = create_db_engine(f"sqlite:///{orig_db}")
    S2 = sessionmaker(bind=eng2, expire_on_commit=False)
    with S2() as db:
        db.add(BusinessProfile(business_name="Mutated Biz", operating_states=["GJ"], primary_activity="mfg", preferred_lang="gu"))
        db.commit()
    eng2.dispose()

    # Simulated failure MUST preserve existing active.db & clean temp files
    with pytest.raises(RuntimeError, match="Simulated restore failure"):
        restore_sqlite_db(bak_db, orig_db, simulate_failure_after_stage=True)
    assert not orig_db.with_suffix(".restore.tmp").exists()
    assert not orig_db.with_suffix(".pre_restore.tmp").exists()

    # Corrupt backup MUST be rejected before touching active.db
    corrupt_bak = tmp_path / "corrupt.db"
    corrupt_bak.write_bytes(b"NOT_SQLITE_DATA")
    with pytest.raises(RuntimeError):
        restore_sqlite_db(corrupt_bak, orig_db)

    # Real restore over existing DB succeeds
    assert restore_sqlite_db(bak_db, orig_db) == "restored"
    eng3 = create_db_engine(f"sqlite:///{orig_db}")
    with sessionmaker(bind=eng3)() as db:
        names = [b.business_name for b in db.query(BusinessProfile).all()]
        assert names == ["Original Biz"]
    eng3.dispose()


# --- 6. Request Logging Privacy ---

def test_logging_redacts_tokens_queries_pii_and_ignores_headers(tmp_path: Path, caplog) -> None:
    eng = create_db_engine(f"sqlite:///{tmp_path / 'log.db'}")
    TS = sessionmaker(bind=eng, expire_on_commit=False)
    with TS() as db:
        init_db_and_seed(eng, db)
    app = create_app()
    app.dependency_overrides[get_db] = lambda: TS()

    with caplog.at_level(logging.INFO, logger="regulens"):
        with TestClient(app) as c:
            c.get(
                "/api/v1/sources?token=super_secret_tok&email=owner@snacks.in&phone=9876543210",
                headers={"Authorization": "Bearer TOP_SECRET_JWT", "Cookie": "session=SECRET_COOKIE"},
            )
    joined = "\n".join(caplog.messages)
    assert "TOP_SECRET_JWT" not in joined
    assert "SECRET_COOKIE" not in joined
    assert "super_secret_tok" not in joined
    assert "owner@snacks.in" not in joined
    assert "9876543210" not in joined
    assert "[REDACTED]" in joined
    eng.dispose()
