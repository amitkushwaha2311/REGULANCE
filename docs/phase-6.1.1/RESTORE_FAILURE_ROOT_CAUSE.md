# RESTORE_FAILURE_ROOT_CAUSE.md — REGULENS (Phase 6.1.1)

**Date:** 18 December 2026  
**File:** `backend/app/db/backup.py` (`restore_sqlite_db`)

## Root Cause of Phase 6.1 Defect
1. After `os.replace(staged_path, target_path)` succeeded, `target_path` **existed**. When `_verify_sqlite_integrity(target_path)` subsequently raised an exception, the `except` block checked `if pre_restore_bak.exists() and not target_path.exists():`—which evaluated to `False`, skipping rollback and leaving the unverified database active.
2. The `finally` block unconditionally executed `pre_restore_bak.unlink(missing_ok=True)`, permanently destroying the only valid recovery snapshot.
