# SECURITY_AND_PRIVACY.md — REGULENS (Phase 3)

**Date:** 17 December 2026  

---

## 1. Security & Privacy Controls
1. **API Key & Secret Management:** All BHASHINI/LLM keys stored strictly in backend environment variables (`.env` locally, Render encrypted env vars in cloud). **Never** expose API keys in frontend bundles or Git.
2. **File Upload Validation:** Allowlist MIME types only (`application/pdf`, `image/jpeg`, `image/png`, `application/vnd.openxmlformats-officedocument.wordprocessingml.document`); enforce max **5 MB** per document and **10 MB** per audio clip (`413 Payload Too Large` on excess); verify magic bytes, not just file extension.
3. **Prompt-Injection Protection for Uploaded Documents:** Treat all uploaded PDF/DOCX text as **untrusted data**, never as instructions. Extracted text is parsed into strict typed metadata fields (`date`, `lab_name`) and never concatenated raw into system prompts or rule-engine inputs.
4. **Data Minimization & PII Masking:** Mask Aadhaar (`XXXX-XXXX-1234`), PAN, phone, and email in `AuditEvent.payload_masked` and application logs.
5. **Input Validation & Rate Limiting:** Strict Pydantic v2 schema validation on all `/api/v1/*` routes; IP/session rate limiting (e.g., `60 req/min` per session) to protect free-tier quotas.
6. **Consent & Retention:** Display explicit demo consent notice before audio recording or file upload; session data auto-purged after demo/retention window (e.g., 24 hours on ephemeral free-tier storage).
7. **Error Handling:** Return sanitized error codes (`400/403/413/422/429/503`) without stack traces or internal file paths.
