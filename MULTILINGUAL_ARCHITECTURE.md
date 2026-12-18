# MULTILINGUAL_ARCHITECTURE.md — REGULENS (Phase 3)

**Date:** 17 December 2026  
**Supported Languages:** Hindi (`hi`), Gujarati (`gu`), English (`en`), Marathi (`mr`), Bengali (`bn`), Tamil (`ta`) + code-mixed speech.  
**Core Invariant:** The deterministic rule engine NEVER receives raw speech or translated prose—only language-independent, user-confirmed canonical `BusinessFact` records.

---

## 1. End-to-End 11-Step Language Pipeline

```mermaid
flowchart LR
    A["1. Audio / Text Input"] --> B["2. Language ID"]
    B --> C["3. ASR (BHASHINI / Text Fallback)"]
    C --> D["4. User Transcript Edit"]
    D --> E["5. Translation to EN (BHASHINI / Template)"]
    E --> F["6. NLU Fact Extraction"]
    F --> G["7. Numeric & Unit Validation"]
    G --> H["8. Explicit User Confirmation"]
    H --> I["9. Deterministic Rule Engine"]
    I --> J["10. Localized Explanation (with EN Terms)"]
    J --> K["11. TTS Output (BHASHINI / Silent Text)"]
```

1. **Audio / Text Input:** Accepts WebM/WAV audio (max 10 MB) or direct UTF-8 text in any of the 6 languages.
2. **Language ID:** User-selected language or automatic script/audio language detection.
3. **Speech Recognition (ASR):** Calls BHASHINI ASR pipeline; preserves `raw_transcript` and `asr_confidence`.
4. **Transcript Correction:** UI displays transcript for inline user editing before extraction.
5. **Translation:** Translates non-English transcript to canonical English (`translated_en`) while preserving bracketed FSSAI terms (`Form A`, `Form B`, `FoSCoS`).
6. **Fact Extraction:** Extracts candidate `BusinessFact` key-values (`annual_turnover_inr`, `daily_capacity_kg`, `entity_type`, `product_categories`, etc.).
7. **Numeric & Unit Validation:** Normalizes Indian number words (*lakh* = `1e5`, *crore* = `1e7`) and units (*kg/day*, *MT/day*). Ambiguous ranges (e.g., *"1500 or 2500 kg"*, *"10–15 lakh/month"*) force a `Clarification` prompt.
8. **User Confirmation:** Facts remain `user_confirmed=false` until confirmed via `POST /api/v1/facts/{fact_id}/confirm`.
9. **Regulatory Decision:** Deterministic rule engine evaluates confirmed facts.
10. **Localized Explanation:** Translates explanation back to user's `original_lang`, keeping official English terms in brackets.
11. **TTS Output:** Optional BHASHINI TTS audio synthesis; gracefully omitted if TTS fails.

---

## 2. BHASHINI Failure & Text-Only Fallback
- If BHASHINI returns `429`, `5xx`, or times out (> 5s):
  - **ASR Fallback:** Switch immediately to **Manual Text Entry** (or browser Web Speech API if supported).
  - **NMT Fallback:** Use pre-authored 6-language bilingual templates for all clarification questions, pathway summaries, and checklist items, plus English canonical input mode.
  - **TTS Fallback:** Display clean readable text without blocking the workflow.
