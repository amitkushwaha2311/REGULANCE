"""6-language processing adapter (AI4Bharat provider interfaces + honest fallback + unit normalization)."""

import re
from typing import Any

from backend.app.core.config import settings
from backend.app.language.providers import (
    AI4BharatASRProvider,
    AI4BharatTranslationProvider,
    AI4BharatTTSProvider,
    ASRProvider,
    TranslationProvider,
    TTSProvider,
)

SUPPORTED_LANGUAGES = {"hi", "gu", "en", "mr", "bn", "ta"}
LOW_CONFIDENCE_THRESHOLD = 0.7

ALLOWED_AUDIO_MIME_TYPES = {
    "audio/wav",
    "audio/x-wav",
    "audio/wave",
    "audio/mpeg",
    "audio/mp3",
    "audio/ogg",
    "audio/webm",
    "audio/mp4",
    "audio/aac",
    "audio/flac",
}

_TURNOVER_LAKH_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(?:lakh|lac|lakhs|लाख|લાખ|लाख|লক্ষ|লাখ|லட்சம்)", re.IGNORECASE)
_TURNOVER_CRORE_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(?:crore|cr|करोड़|કરોડ|कोटी|কোটি|கோடி)", re.IGNORECASE)
_CAPACITY_KG_RE = re.compile(
    r"(\d+(?:\.\d+)?)\s*(?:kg|kilo|किलो|કિલો|किलो|কেজি|கிலோ)(?:/day|\s*per\s*day|\s*प्रतिदिन|\s*रोज़|\s*રોજ|\s*दिन)?",
    re.IGNORECASE,
)
_CAPACITY_MT_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(?:mt|tonne|tonnes|ton|टन)", re.IGNORECASE)
_AMBIGUOUS_RANGE_RE = re.compile(
    r"\b\d+(?:\.\d+)?\s*(?:or|to|-|/|के|से|या|अथवा|किंवा|અથવા|বা|அல்லது)\s*\d+(?:\.\d+)?\b",
    re.IGNORECASE,
)


def is_ai4bharat_configured() -> bool:
    return bool(settings.ai4bharat_asr_url or settings.ai4bharat_nmt_url or settings.ai4bharat_tts_url)


def _default_asr_provider() -> ASRProvider:
    return AI4BharatASRProvider(
        endpoint_url=settings.ai4bharat_asr_url,
        api_token=settings.ai4bharat_api_token,
        timeout_seconds=settings.ai4bharat_timeout_seconds,
        max_response_bytes=settings.ai4bharat_max_response_bytes,
    )


def _default_translation_provider() -> TranslationProvider:
    return AI4BharatTranslationProvider(
        endpoint_url=settings.ai4bharat_nmt_url,
        api_token=settings.ai4bharat_api_token,
        timeout_seconds=settings.ai4bharat_timeout_seconds,
        max_response_bytes=settings.ai4bharat_max_response_bytes,
    )


def _default_tts_provider() -> TTSProvider:
    return AI4BharatTTSProvider(
        endpoint_url=settings.ai4bharat_tts_url,
        api_token=settings.ai4bharat_api_token,
        timeout_seconds=settings.ai4bharat_timeout_seconds,
        max_response_bytes=settings.ai4bharat_max_response_bytes,
    )


def _matches_audio_magic(content: bytes, base_mime: str) -> bool:
    if base_mime in {"audio/wav", "audio/x-wav", "audio/wave"}:
        return len(content) >= 12 and content[:4] == b"RIFF" and content[8:12] == b"WAVE"
    if base_mime in {"audio/mpeg", "audio/mp3"}:
        return content.startswith(b"ID3") or (len(content) >= 2 and content[0] == 0xFF and (content[1] & 0xE0) == 0xE0)
    if base_mime == "audio/ogg":
        return content.startswith(b"OggS")
    if base_mime == "audio/flac":
        return content.startswith(b"fLaC")
    if base_mime == "audio/webm":
        return content.startswith(b"\x1a\x45\xdf\xa3")
    if base_mime == "audio/mp4":
        return len(content) >= 8 and content[4:8] == b"ftyp"
    if base_mime == "audio/aac":
        return len(content) >= 2 and content[0] == 0xFF and (content[1] & 0xF6) == 0xF0
    return False


def validate_audio_bytes(audio_bytes: bytes, mime_type: str | None) -> None:
    """Validate audio payload size, MIME type, and magic-byte signature."""
    if not audio_bytes:
        raise ValueError("EMPTY_FILE")
    if len(audio_bytes) > settings.max_audio_upload_bytes:
        raise ValueError("AUDIO_TOO_LARGE")
    base_mime = (mime_type or "").split(";", 1)[0].strip().lower()
    if base_mime not in ALLOWED_AUDIO_MIME_TYPES:
        raise ValueError("UNSUPPORTED_MEDIA_TYPE")
    if not _matches_audio_magic(audio_bytes, base_mime):
        raise ValueError("MAGIC_BYTE_MISMATCH")


def transcribe_audio_or_fallback(
    audio_bytes: bytes,
    lang: str,
    *,
    provider: ASRProvider | None = None,
) -> dict[str, Any]:
    """Transcribe audio via ASRProvider if configured; otherwise return honest text-only fallback."""
    if lang not in SUPPORTED_LANGUAGES:
        raise ValueError(f"Unsupported language: {lang}")
    if len(audio_bytes) > settings.max_audio_upload_bytes:
        raise ValueError("AUDIO_TOO_LARGE")

    active_provider = provider or _default_asr_provider()
    return active_provider.transcribe(audio_bytes, lang)


def translate_text_or_fallback(
    text: str,
    source_lang: str,
    target_lang: str,
    *,
    provider: TranslationProvider | None = None,
) -> dict[str, Any]:
    """Translate text while preserving official FSSAI terms; honest fallback if provider unavailable."""
    if source_lang not in SUPPORTED_LANGUAGES or target_lang not in SUPPORTED_LANGUAGES:
        raise ValueError("Unsupported language code")

    active_provider = provider or _default_translation_provider()
    return active_provider.translate(text, source_lang, target_lang)


def synthesize_speech_or_fallback(
    text: str,
    lang: str,
    *,
    provider: TTSProvider | None = None,
) -> dict[str, Any]:
    """Optional TTS; returns tts_available=False gracefully when offline/unconfigured."""
    if lang not in SUPPORTED_LANGUAGES:
        raise ValueError("Unsupported language code")

    active_provider = provider or _default_tts_provider()
    return active_provider.synthesize(text, lang)


def extract_candidate_facts_from_text(text: str) -> list[dict[str, Any]]:
    """Deterministic regex/unit extractor for turnover, capacity, and special-category keywords."""
    facts: list[dict[str, Any]] = []
    lower = text.lower()

    # Check ambiguous ranges (e.g. "1500 or 2500", "10 to 15 lakh", "500-1000 kg") -> never guess
    if _AMBIGUOUS_RANGE_RE.search(lower):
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

    if any(w in lower for w in ("multiple states", "multi-state", "two states", "कई राज्यों", "अनेक राज्यों")):
        facts.append({"fact_key": "multi_state_operations", "value": True, "unit": None, "confidence": 0.85})

    return facts


def extract_merged_candidates(raw_transcript: str, translated_en: str) -> list[dict[str, Any]]:
    """Extract candidates from raw transcript and English translation without duplicating fact_keys."""
    candidates_by_key: dict[str, dict[str, Any]] = {}
    for source_text in (raw_transcript, translated_en):
        if not source_text:
            continue
        for item in extract_candidate_facts_from_text(source_text):
            key = item["fact_key"]
            existing = candidates_by_key.get(key)
            if existing is None or item["confidence"] > existing["confidence"]:
                candidates_by_key[key] = item
    return list(candidates_by_key.values())
