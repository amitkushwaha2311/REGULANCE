"""Phase 6.1.1 Regression Tests: SQLite Restore Rollback, Nginx TLS, Rate-Limiter Lifecycle, Production CORS."""

import os
import sqlite3
from pathlib import Path

import pytest

from backend.app.core.config import Settings
from backend.app.core.security import ProcessLocalRateLimiter, resolve_client_ip
from backend.app.db import backup as backup_mod
from backend.app.db.backup import restore_sqlite_db


def _create_marker_db(path: Path, marker: str) -> None:
    conn = sqlite3.connect(str(path))
    conn.execute("CREATE TABLE IF NOT EXISTS markers (val TEXT NOT NULL)")
    conn.execute("DELETE FROM markers")
    conn.execute("INSERT INTO markers (val) VALUES (?)", (marker,))
    conn.commit()
    conn.close()


def _read_marker(path: Path) -> str:
    conn = sqlite3.connect(str(path))
    try:
        row = conn.execute("SELECT val FROM markers").fetchone()
        return row[0] if row else ""
    finally:
        conn.close()


# --- 1. SQLite Restore Rollback Regression Tests ---

def test_invalid_backup_rejected_before_touching_original(tmp_path: Path) -> None:
    target = tmp_path / "target.db"
    bad_bak = tmp_path / "bad.db"
    _create_marker_db(target, "ORIGINAL")
    bad_bak.write_bytes(b"CORRUPT_HEADER")

    with pytest.raises(RuntimeError):
        restore_sqlite_db(bad_bak, target)
    assert _read_marker(target) == "ORIGINAL"


def test_staging_failure_leaves_original_unchanged(tmp_path: Path) -> None:
    target = tmp_path / "target.db"
    bak = tmp_path / "bak.db"
    _create_marker_db(target, "ORIGINAL")
    _create_marker_db(bak, "BACKUP")

    with pytest.raises(RuntimeError, match="Simulated restore failure"):
        restore_sqlite_db(bak, target, simulate_failure_after_stage=True)
    assert _read_marker(target) == "ORIGINAL"
    assert not target.with_suffix(".restore.tmp").exists()
    assert not target.with_suffix(".pre_restore.bak").exists()


def test_replacement_failure_leaves_original_unchanged(tmp_path: Path, monkeypatch) -> None:
    target = tmp_path / "target.db"
    bak = tmp_path / "bak.db"
    _create_marker_db(target, "ORIGINAL")
    _create_marker_db(bak, "BACKUP")

    real_replace = os.replace

    def fail_on_staged_replace(src, dst):
        if str(src).endswith(".restore.tmp"):
            raise OSError("Simulated replace failure")
        return real_replace(src, dst)

    monkeypatch.setattr(backup_mod.os, "replace", fail_on_staged_replace)
    with pytest.raises(OSError, match="Simulated replace failure"):
        restore_sqlite_db(bak, target)
    assert _read_marker(target) == "ORIGINAL"
    assert not target.with_suffix(".pre_restore.bak").exists()


def test_post_replacement_verification_failure_restores_original(tmp_path: Path, monkeypatch) -> None:
    """Reproduces exact Phase 6.1 defect: target exists after replace, verify fails -> must restore ORIGINAL."""
    target = tmp_path / "target.db"
    bak = tmp_path / "bak.db"
    _create_marker_db(target, "ORIGINAL")
    _create_marker_db(bak, "BACKUP")

    real_verify = backup_mod._verify_sqlite_integrity
    calls = {"count": 0}

    def fail_on_post_replace_verify(db_path: Path) -> None:
        calls["count"] += 1
        # Call 1: backup_path, Call 2: pre_restore_bak, Call 3: staged_path, Call 4: replaced target_path
        if calls["count"] == 4 and db_path == target:
            raise RuntimeError("Simulated post-replacement integrity failure")
        return real_verify(db_path)

    monkeypatch.setattr(backup_mod, "_verify_sqlite_integrity", fail_on_post_replace_verify)
    with pytest.raises(RuntimeError, match="Simulated post-replacement integrity failure"):
        restore_sqlite_db(bak, target)

    # ORIGINAL must be recovered even though target existed!
    assert _read_marker(target) == "ORIGINAL"
    assert not target.with_suffix(".restore.tmp").exists()
    assert not target.with_suffix(".rollback.tmp").exists()
    assert not target.with_suffix(".pre_restore.bak").exists()


def test_rollback_failure_preserves_recovery_snapshot(tmp_path: Path, monkeypatch) -> None:
    target = tmp_path / "target.db"
    bak = tmp_path / "bak.db"
    _create_marker_db(target, "ORIGINAL")
    _create_marker_db(bak, "BACKUP")

    real_verify = backup_mod._verify_sqlite_integrity
    real_replace = os.replace
    calls = {"verify": 0}

    def fail_post_replace(db_path: Path) -> None:
        calls["verify"] += 1
        if calls["verify"] == 4 and db_path == target:
            raise RuntimeError("Post-replace verify failed")
        return real_verify(db_path)

    def fail_rollback_replace(src, dst):
        if str(src).endswith(".rollback.tmp"):
            raise OSError("Rollback replace failed")
        return real_replace(src, dst)

    monkeypatch.setattr(backup_mod, "_verify_sqlite_integrity", fail_post_replace)
    monkeypatch.setattr(backup_mod.os, "replace", fail_rollback_replace)

    with pytest.raises(RuntimeError, match="Recovery snapshot preserved"):
        restore_sqlite_db(bak, target)

    # Recovery snapshot MUST survive so operator can still recover ORIGINAL
    snap = target.with_suffix(".pre_restore.bak")
    assert snap.exists()
    assert _read_marker(snap) == "ORIGINAL"


def test_successful_restore_replaces_content_and_cleans_temps(tmp_path: Path) -> None:
    target = tmp_path / "target.db"
    bak = tmp_path / "bak.db"
    _create_marker_db(target, "ORIGINAL")
    _create_marker_db(bak, "BACKUP")

    assert restore_sqlite_db(bak, target) == "restored"
    assert _read_marker(target) == "BACKUP"
    backup_mod._verify_sqlite_integrity(target)
    assert not target.with_suffix(".restore.tmp").exists()
    assert not target.with_suffix(".rollback.tmp").exists()
    assert not target.with_suffix(".pre_restore.bak").exists()


# --- 2. Nginx TLS Configuration Static Tests ---

def test_nginx_tls_option_a_complete_and_valid_contexts() -> None:
    main_conf = Path("deploy/nginx.conf.example").read_text(encoding="utf-8")
    site_conf = Path("deploy/nginx_upload_limits.conf.example").read_text(encoding="utf-8")
    assert "http {" in main_conf
    assert "limit_req_zone $binary_remote_addr zone=regulens_api:10m rate=60r/m;" in main_conf
    assert "Option A: Nginx Terminates TLS" in site_conf
    assert "listen 443 ssl http2;" in site_conf
    assert "ssl_certificate     /etc/nginx/ssl/regulens.crt.placeholder;" in site_conf
    assert "ssl_certificate_key /etc/nginx/ssl/regulens.key.placeholder;" in site_conf
    assert "return 301 https://$host$request_uri;" in site_conf
    assert "client_max_body_size 11m;" in site_conf
    assert "limit_req zone=regulens_api" in site_conf


# --- 3. Process-Local Rate Limiter Bounded Memory Lifecycle ---

def test_rate_limiter_expires_inactive_keys_and_bounds_memory() -> None:
    limiter = ProcessLocalRateLimiter(rpm=2, window_seconds=60, max_keys=5, cleanup_interval_seconds=60)
    # 5 distinct clients at t=0
    for i in range(5):
        allowed, _ = limiter.check(f"ip_{i}", now=0.0)
        assert allowed is True
    assert limiter.active_key_count() == 5

    # Advance past window (t=61) -> cleanup removes all 5 expired keys before inserting new key
    allowed, _ = limiter.check("ip_new", now=61.0)
    assert allowed is True
    assert limiter.active_key_count() == 1

    # Flood with 50 distinct active keys at t=62 -> bounded at max_keys=5 without disabling rate limiting
    for i in range(50):
        limiter.check(f"flood_{i}", now=62.0)
    assert limiter.active_key_count() == 5

    # Active client after flood window expires (t=130) still gets 429 + Retry-After when exceeding rpm=2
    assert limiter.check("hot_client", now=130.0) == (True, 0)
    assert limiter.check("hot_client", now=131.0) == (True, 0)
    allowed, retry_after = limiter.check("hot_client", now=132.0)
    assert allowed is False
    assert retry_after >= 58

    # Trusted proxy resolution intact
    ip, spoof = resolve_client_ip("10.0.0.1", "203.0.113.5", ["10.0.0.0/8"])
    assert ip == "203.0.113.5" and spoof is False


# --- 4. Production CORS Defaults Hardening ---

def test_production_cors_rejects_defaults_and_unsafe_origins() -> None:
    # Default allowed_origins includes localhost -> MUST be rejected in production
    with pytest.raises(ValueError, match="local/loopback"):
        Settings(app_env="production", database_url="postgresql://u:p@db:5432/regulens")

    # Wildcard rejected
    with pytest.raises(ValueError, match="ALLOWED_ORIGINS"):
        Settings(app_env="production", allowed_origins=["*"], database_url="postgresql://u:p@db:5432/regulens")

    # Empty rejected
    with pytest.raises(ValueError, match="ALLOWED_ORIGINS"):
        Settings(app_env="production", allowed_origins=[], database_url="postgresql://u:p@db:5432/regulens")

    # Loopback rejected by default
    with pytest.raises(ValueError, match="local/loopback"):
        Settings(app_env="production", allowed_origins=["http://127.0.0.1:3000"], database_url="postgresql://u:p@db:5432/regulens")

    # Valid HTTPS production origin accepted
    ok = Settings(app_env="production", allowed_origins=["https://regulens.in"], database_url="postgresql://u:p@db:5432/regulens")
    assert ok.allowed_origins == ["https://regulens.in"]

    # Development localhost remains functional
    dev = Settings(app_env="development")
    assert "http://localhost:3000" in dev.allowed_origins

    # Explicit opt-in for local production testing
    opt_in = Settings(
        app_env="production",
        allowed_origins=["http://localhost:3000"],
        allow_local_origins_in_production=True,
        database_url="postgresql://u:p@db:5432/regulens",
    )
    assert opt_in.allow_local_origins_in_production is True
