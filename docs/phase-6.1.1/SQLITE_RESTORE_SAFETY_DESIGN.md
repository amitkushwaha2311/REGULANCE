# SQLITE_RESTORE_SAFETY_DESIGN.md — REGULENS (Phase 6.1.1)

**Date:** 18 December 2026  
**Implementation:** `backend/app/db/backup.py`

## Safe Restore Sequence
1. Validate `backup_path` existence and `PRAGMA integrity_check` before touching `target_path`.
2. Dispose active SQLAlchemy pool if `engine_to_dispose` is passed.
3. Create a verified pre-restore recovery snapshot (`pre_restore_bak = target_path.with_suffix(".pre_restore.bak")`) via `backup_sqlite_db()`.
4. Stage `backup_path` into `.restore.tmp` via `sqlite3.Connection.backup()` and verify `PRAGMA integrity_check`.
5. Atomically replace `target_path` via `os.replace(staged_path, target_path)` and verify `PRAGMA integrity_check(target_path)`.
6. **Only after post-replacement verification succeeds** (`restore_verified = True`) is `pre_restore_bak` removed.
7. On any failure after snapshot creation, stage rollback from `pre_restore_bak` to `.rollback.tmp`, atomically replace `target_path` (even when `target_path` already exists), verify `PRAGMA integrity_check`, and only then delete `pre_restore_bak`. If rollback itself fails, `pre_restore_bak` is **preserved** and a descriptive `RuntimeError` is raised.
