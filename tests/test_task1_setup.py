"""Task 1 tests: configuration and SQLite foreign-key enforcement."""

from sqlalchemy import text

from backend.app.core.config import settings
from backend.app.db.session import create_db_engine


def test_settings_defaults() -> None:
    assert settings.rule_engine_version == "1.0.0"
    assert settings.max_doc_upload_bytes == 5 * 1024 * 1024
    assert settings.max_audio_upload_bytes == 10 * 1024 * 1024


def test_sqlite_foreign_keys_enabled(tmp_path) -> None:
    db_file = tmp_path / "test_fk.db"
    eng = create_db_engine(f"sqlite:///{db_file}")
    with eng.connect() as conn:
        res = conn.execute(text("PRAGMA foreign_keys")).scalar()
        assert res == 1
    eng.dispose()
