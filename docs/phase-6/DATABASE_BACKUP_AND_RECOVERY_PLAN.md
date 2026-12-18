# DATABASE_BACKUP_AND_RECOVERY_PLAN.md — REGULENS (Phase 6)

**Date:** 18 December 2026  
**Implementation:** `backend/app/db/backup.py`

## 1. SQLite Online Backup Strategy
- **Mechanism:** Uses `sqlite3.Connection.backup()` (safe while DB is active; never raw `cp`/`Copy-Item`).
- **Verification:** Immediately runs `PRAGMA integrity_check` on the backup file (`"ok"` required).
- **Storage & Retention:** Local encrypted/access-restricted backup directory (`backups/YYYY-MM-DD/`); retain 7 daily + 4 weekly snapshots (never upload DB contents to external services).
- **RPO / RTO:** RPO ≤ 24 hours (daily automated backup, or pre-demo snapshot); RTO ≤ 5 minutes via `restore_sqlite_db()`.
- **Tested:** Verified end-to-end on temporary DBs in `tests/test_phase6_operational.py::test_sqlite_online_backup_and_restore`.
