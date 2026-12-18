# PHASE_5_MULTILINGUAL_VALIDATION.md — REGULENS (Phase 5)

**Date:** 17 December 2026  

## Verification Results (`hi`, `gu`, `en`, `mr`, `bn`, `ta`)
- **All 6 Languages Supported:** Verified in `test_task7_multilingual.py` (`test_all_six_languages_supported`).
- **Numeric, Unit & Code-Mixed Extraction:** Tested Hindi (`80 लाख` → `8000000.0`), Hinglish (`1.2 crore` → `12000000.0`), Gujarati (`300 કિલો` → `300.0`, `Dubai export`), Marathi (`Amazon` → `marketplace_seller`), and English (`ashwagandha` → `has_nutraceutical_or_therapeutic_claim`).
- **Ambiguous Range Safety:** `1500 or 2500 kg` returns `[]` rather than guessing (`test_ambiguous_range_not_guessed`).
- **Honest BHASHINI Offline Fallback:** Returns `fallback_used=True`, `tts_available=False`, and never fabricates transcription when BHASHINI credentials are absent. *(Live BHASHINI API round-trip is `BLOCKED` pending team credentials; mocked/offline fallback is `PASS`).*
- **Status:** **PASS (Offline/Fallback Mode Verified; Live BHASHINI Credentials Pending)**
