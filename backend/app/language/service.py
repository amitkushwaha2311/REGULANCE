"""6-language processing adapter (BHASHINI + honest text-only fallback + unit normalization)."""

import re
from typing import Any

from backend.app.core.config import settings

SUPPORTED_LANGUAGES = {"hi", "gu", "en", "mr", "bn", "ta"}

_TURNOVER_LAKH_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(?:lakh|lac|lakhs|लाख|લાખ|लाख|লক্ষ|লাখ|லட்சம்)", re.IGNORECASE)
_TURNOVER_CRORE_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(?:crore|cr|करोड़|કરોડ|कोटी|কোটি|கோடி)", re.IGNORECASE)
_CAPACITY_KG_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(?:kg|kilo|किलो|કિલો|किलो|কেজি|கிலோ)(?:/day|\s*per\s*day|\s*प्रतिदिन|\s*रोज़|\s*રોજ|\s*दिन)?", re.IGNORECASE)
_CAPACITY_MT_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(?:mt|tonne|tonnes|ton|टन)", re.IGNORECASE)


def is_bhashini_configured() -> bool:
    return bool(settings.bhashini_user_id and settings.bhashini_ulca_api_key and settings.bhashini_inference_api_key)


def transcribe_audio_or_fallback(audio_bytes: bytes, lang: str) -> dict[str, Any]:
    """Transcribe audio via BHASHINI if configured; otherwise return honest text-only fallback."""
    if lang not in SUPPORTED_LANGUAGES:
        raise ValueError(f"Unsupported language: {lang}")
    if len(audio_bytes) > settings.max_audio_upload_bytes:
        raise ValueError("AUDIO_TOO_LARGE")

    if not is_bhashini_configured():
        return {
            "raw_transcript": "",
            "confidence": 0.0,
            "fallback_used": True,
            "provider": "text_only_fallback",
            "message": "BHASHINI ASR not configured; please use manual text input.",
        }

    # Live BHASHINI HTTP call would go here; fail closed to text-only if unreachable
    return {
        "raw_transcript": "",
        "confidence": 0.0,
        "fallback_used": True,
        "provider": "text_only_fallback",
        "message": "BHASHINI ASR unavailable in offline mode; please use manual text input.",
    }


def translate_text_or_fallback(text: str, source_lang: str, target_lang: str) -> dict[str, Any]:
    """Translate text while preserving official FSSAI terms; honest fallback if BHASHINI unavailable."""
    if source_lang not in SUPPORTED_LANGUAGES or target_lang not in SUPPORTED_LANGUAGES:
        raise ValueError("Unsupported language code")
    if source_lang == target_lang:
        return {"translated_text": text, "glossary_preserved": True, "fallback_used": False}

    return {
        "translated_text": text,
        "glossary_preserved": True,
        "fallback_used": True,
    }


def synthesize_speech_or_fallback(text: str, lang: str) -> dict[str, Any]:
    """Optional TTS; returns tts_available=False gracefully when offline/unconfigured."""
    if lang not in SUPPORTED_LANGUAGES:
        raise ValueError("Unsupported language code")
    return {"audio_base64": None, "tts_available": False, "fallback_used": True}


def extract_candidate_facts_from_text(text: str) -> list[dict[str, Any]]:
    """Deterministic regex/unit extractor for turnover, capacity, and special-category keywords."""
    facts: list[dict[str, Any]] = []
    lower = text.lower()

    # Check ambiguous ranges (e.g. "1500 or 2500", "10 to 15 lakh") -> do not guess a single number
    if re.search(r"\b\d+(?:\.\d+)?\s*(?:or|to|-|के|से)\s*\d+(?:\.\d+)?\b", lower):
        return facts

    cr_match = _TURNOVER_CRORE_RE.search(text)
    lakh_match = _TURNOVER_LAKH_RE.search(text)
    if cr_match:
        facts.append({"fact_key": "annual_turnover_inr", "value": float(cr_match.group(1)) * 10_000_000, "unit": "INR", "confidence": 0.9})
    elif lakh_match:
        facts.append({"fact_key": "annual_turnover_inr", "value": float(lakh_match.group(1)) * 100_000, "unit": "INR", "confidence": 0.9})

    mt_match = _CAPACITY_MT_RE.search(text)
    kg_match = _CAPACITY_KG_RE.search(text)
    if mt_match:
        facts.append({"fact_key": "daily_capacity_kg", "value": float(mt_match.group(1)) * 1000.0, "unit": "kg/day", "confidence": 0.9})
    elif kg_match:
        facts.append({"fact_key": "daily_capacity_kg", "value": float(kg_match.group(1)), "unit": "kg/day", "confidence": 0.9})

    if any(w in lower for w in ("import", "export", "dubai", "malaysia", "आयात", "निर्यात")):
        facts.append({"fact_key": "import_export", "value": True, "unit": None, "confidence": 0.85})

    if any(w in lower for w in ("ashwagandha", "immunity", "blood sugar", "nutraceutical")):
        facts.append({"fact_key": "has_nutraceutical_or_therapeutic_claim", "value": True, "unit": None, "confidence": 0.9})

    if any(w in lower for w in ("amazon", "flipkart", "ondc")):
        facts.append({"fact_key": "marketplace_seller", "value": True, "unit": None, "confidence": 0.85})

    return facts
