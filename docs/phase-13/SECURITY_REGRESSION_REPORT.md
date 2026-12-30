# REGULENS — Phase 13 Security Regression Report

**Date:** 2026-12-30

- Verified cross-business isolation (`403 FORBIDDEN` / `404 NOT_FOUND`) across facts, interactions, evaluations, decision packs, JSON/PDF exports, document verification, and escalations.
- Verified PII masking, upload MIME/magic-byte/bounded-read enforcement, provider token redaction, and `UQ-01` non-bypassability.
