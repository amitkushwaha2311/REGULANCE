"""Task 7 tests: 6-language support, unit normalization, and BHASHINI offline fallback."""

import pytest

from backend.app.language.service import (
    SUPPORTED_LANGUAGES,
    extract_candidate_facts_from_text,
    synthesize_speech_or_fallback,
    transcribe_audio_or_fallback,
    translate_text_or_fallback,
)


def test_all_six_languages_supported() -> None:
    assert SUPPORTED_LANGUAGES == {"hi", "gu", "en", "mr", "bn", "ta"}
    for lang in SUPPORTED_LANGUAGES:
        res = transcribe_audio_or_fallback(b"RIFF....WAVE", lang)
        assert res["fallback_used"] is True
        tts = synthesize_speech_or_fallback("Test", lang)
        assert tts["tts_available"] is False


@pytest.mark.parametrize(
    ("utterance", "expected_key", "expected_val"),
    [
        ("मेरा सालाना टर्नओवर 80 लाख है", "annual_turnover_inr", 8_000_000.0),
        ("Sir, mera Pune mein turnover 1.2 crore aur capacity 150 kg per day hai", "annual_turnover_inr", 12_000_000.0),
        ("રોજની ક્ષમતા 300 કિલો છે", "daily_capacity_kg", 300.0),
        ("Ahmedabad GIDC ma unit chhe, Dubai export karvanu chhe", "import_export", True),
        ("We make ashwagandha snacks that control blood sugar", "has_nutraceutical_or_therapeutic_claim", True),
        ("Aamhi Amazon var vikto", "marketplace_seller", True),
    ],
)
def test_multilingual_fact_extraction(utterance: str, expected_key: str, expected_val) -> None:
    extracted = {f["fact_key"]: f["value"] for f in extract_candidate_facts_from_text(utterance)}
    assert extracted[expected_key] == expected_val


def test_ambiguous_range_not_guessed() -> None:
    extracted = extract_candidate_facts_from_text("રોજનું 1500 or 2500 kg જેવું બને છે")
    assert extracted == []


def test_translation_preserves_terms_in_fallback() -> None:
    out = translate_text_or_fallback("Form B required on FoSCoS", "en", "hi")
    assert "Form B" in out["translated_text"]
    assert out["glossary_preserved"] is True
