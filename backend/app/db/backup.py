"""Safe SQLite online backup, staged atomic restore, and integrity verification."""

import os
import sqlite3
from pathlib import Path
from typing import Any


def _verify_sqlite_integrity(db_path: Path) -> None:
    conn = sqlite3.connect(str(db_path))
    try:
        row = conn.execute("PRAGMA integrity_check").fetchone()
        if not row or row[0] != "ok":
            raise RuntimeError("SQLite integrity_check failed.")
    finally:
        conn.close()


def backup_sqlite_db(source_path: Path, backup_path: Path) -> str:
    """Create a staged online backup using sqlite3.Connection.backup() and verify integrity."""
    if not source_path.exists():
        raise FileNotFoundError("Source database not found.")
    backup_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_backup = backup_path.with_suffix(".backup.tmp")
    src_conn = sqlite3.connect(str(source_path))
    dst_conn = sqlite3.connect(str(tmp_backup))
    try:
        src_conn.backup(dst_conn)
    except Exception:
        dst_conn.close()
        src_conn.close()
        tmp_backup.unlink(missing_ok=True)
        raise
    dst_conn.close()
    src_conn.close()

    try:
        _verify_sqlite_integrity(tmp_backup)
        os.replace(tmp_backup, backup_path)
        return "ok"
    except Exception:
        tmp_backup.unlink(missing_ok=True)
        raise


def restore_sqlite_db(
    backup_path: Path,
    target_path: Path,
    *,
    engine_to_dispose: Any | None = None,
    simulate_failure_after_stage: bool = False,
) -> str:
    """Validate backup, snapshot original target, stage restore, replace, and verify.

    Preserves the recovery snapshot until post-replacement verification succeeds.
    If any post-replacement step fails, rolls back to the original target even when
    target_path already exists, and preserves the recovery snapshot if rollback fails.
    """
    if not backup_path.exists():
        raise FileNotFoundError("Backup database not found.")

    # 1. Validate backup file and SQLite integrity before touching target_path
    try:
        _verify_sqlite_integrity(backup_path)
    except sqlite3.DatabaseError as exc:
        raise RuntimeError("Invalid or corrupt backup database.") from exc

    # 2. Release active SQLAlchemy pool connections if provided
    if engine_to_dispose is not None:
        engine_to_dispose.dispose()

    target_path.parent.mkdir(parents=True, exist_ok=True)
    staged_path = target_path.with_suffix(".restore.tmp")
    staged_rollback = target_path.with_suffix(".rollback.tmp")
    pre_restore_bak = target_path.with_suffix(".pre_restore.bak")

    has_recovery_snapshot = False
    restore_verified = False

    try:
        # 3. Create verified pre-restore recovery snapshot if target exists
        if target_path.exists():
            backup_sqlite_db(target_path, pre_restore_bak)
            has_recovery_snapshot = True

        # 4. Stage backup into temporary file on same filesystem and verify
        src_conn = sqlite3.connect(str(backup_path))
        dst_conn = sqlite3.connect(str(staged_path))
        try:
            src_conn.backup(dst_conn)
        finally:
            dst_conn.close()
            src_conn.close()

        _verify_sqlite_integrity(staged_path)

        if simulate_failure_after_stage:
            raise RuntimeError("Simulated restore failure after staging.")

        # 5. Atomically replace target and verify replaced target
        os.replace(staged_path, target_path)
        _verify_sqlite_integrity(target_path)

        restore_verified = True
        return "restored"
    except Exception as restore_exc:
        if has_recovery_snapshot and pre_restore_bak.exists():
            try:
                backup_sqlite_db(pre_restore_bak, staged_rollback)
                os.replace(staged_rollback, target_path)
                _verify_sqlite_integrity(target_path)
                pre_restore_bak.unlink(missing_ok=True)
            except Exception as rollback_exc:
                raise RuntimeError(
                    f"Restore failed ({restore_exc}); rollback also failed ({rollback_exc}). "
                    f"Recovery snapshot preserved."
                ) from rollback_exc
        raise
    finally:
        staged_path.unlink(missing_ok=True)
        staged_rollback.unlink(missing_ok=True)
        if restore_verified:
            pre_restore_bak.unlink(missing_ok=True)
