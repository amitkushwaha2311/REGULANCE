# SECURITY_REVIEW.md — REGULENS (Phase 6.1.1.4)

**Date:** 18 December 2026  

- `https://0x`, `https://0X`, `https://example.0x`, `https://example.0X`, and `https://0x.0x` are rejected in production.
- `https://0xg`, `https://example.0xg`, and `https://regulens.in` remain accepted.
- Preserved: fail-closed rate limiter (`security.py`), SQLite rollback (`backup.py`), Nginx TLS Option A (`deploy/`), `allow_credentials=False`, regulatory corpus, and `UQ-01` unresolved status.
- Secrets & Scope: `.env` absent, `.env.example` clean, zero frontend/deployment/Phase 7 changes.
