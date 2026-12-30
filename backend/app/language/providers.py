"""Provider interfaces and AI4Bharat-compatible adapters with honest offline fallbacks for ASR, NMT, and TTS."""

import base64
import binascii
import math
from typing import Any, Protocol
from urllib.parse import urlsplit

import httpx

INDIC_ASR_LANGUAGES = {"hi", "gu", "mr", "bn", "ta"}
INDIC_TTS_LANGUAGES = {"hi", "gu", "mr", "bn", "ta"}
DEFAULT_MAX_RESPONSE_BYTES = 2 * 1024 * 1024
MAX_TRANSCRIPT_CHARS = 20_000
MAX_TRANSLATION_INPUT_CHARS = 10_000


class ResponseTooLargeError(ValueError):
    """Raised when an external provider response exceeds max_response_bytes."""


class ASRProvider(Protocol):
    """Speech-to-text provider interface."""

    def transcribe(self, audio_bytes: bytes, lang: str) -> dict[str, Any]:
        """Transcribe audio bytes in the specified language or return an honest fallback."""


class TranslationProvider(Protocol):
    """Text translation provider interface."""

    def translate(self, text: str, source_lang: str, target_lang: str) -> dict[str, Any]:
        """Translate text between supported languages or return an honest fallback."""


class TTSProvider(Protocol):
    """Text-to-speech provider interface."""

    def synthesize(self, text: str, lang: str) -> dict[str, Any]:
        """Synthesize speech audio or return an honest unavailable response."""


class _BaseAI4BharatProvider:
    """Shared HTTP client, token, timeout, and bounded-response handling for AI4Bharat-compatible endpoints."""

    _TRANSIENT_STATUS_CODES = {502, 503, 504}

    def __init__(
        self,
        *,
        endpoint_url: str,
        api_token: str = "",
        timeout_seconds: float = 5.0,
        max_response_bytes: int = DEFAULT_MAX_RESPONSE_BYTES,
        max_retries: int = 1,
        http_client: httpx.Client | None = None,
    ) -> None:
        self.endpoint_url = endpoint_url.strip()
        self.api_token = api_token.strip()
        self.timeout_seconds = timeout_seconds
        self.max_response_bytes = max_response_bytes
        self.max_retries = max(0, min(2, max_retries))
        self._http_client = http_client

    @property
    def is_configured(self) -> bool:
        return bool(self.endpoint_url)

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.api_token:
            headers["Authorization"] = f"Bearer {self.api_token}"
        return headers

    def _read_bounded_json(self, resp: httpx.Response) -> dict[str, Any]:
        resp.raise_for_status()
        content_len = resp.headers.get("content-length")
        if content_len and content_len.isdigit() and int(content_len) > self.max_response_bytes:
            raise ResponseTooLargeError("RESPONSE_TOO_LARGE")
        raw = resp.content
        if len(raw) > self.max_response_bytes:
            raise ResponseTooLargeError("RESPONSE_TOO_LARGE")
        data = resp.json()
        if not isinstance(data, dict):
            raise ValueError("Invalid provider response shape")
        return data

    def _post_json(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Execute a bounded POST JSON request with safe retry on transient failures only."""
        attempts = self.max_retries + 1
        last_exc: Exception | None = None
        for attempt in range(attempts):
            try:
                if self._http_client is not None:
                    resp = self._http_client.post(
                        self.endpoint_url,
                        json=payload,
                        headers=self._headers(),
                        timeout=self.timeout_seconds,
                    )
                    return self._read_bounded_json(resp)
                with httpx.Client(timeout=self.timeout_seconds) as client:
                    resp = client.post(self.endpoint_url, json=payload, headers=self._headers())
                    return self._read_bounded_json(resp)
            except (httpx.TimeoutException, httpx.ConnectError) as exc:
                last_exc = exc
                if attempt < attempts - 1:
                    continue
                raise
            except httpx.HTTPStatusError as exc:
                last_exc = exc
                if exc.response.status_code in self._TRANSIENT_STATUS_CODES and attempt < attempts - 1:
                    continue
                raise
        assert last_exc is not None
        raise last_exc


class AI4BharatASRProvider(_BaseAI4BharatProvider):
    """AI4Bharat IndicConformer ASR adapter (hi, gu, mr, bn, ta) with honest fallback."""

    def transcribe(self, audio_bytes: bytes, lang: str) -> dict[str, Any]:
        if lang not in INDIC_ASR_LANGUAGES:
            return {
                "raw_transcript": "",
                "confidence": 0.0,
                "fallback_used": True,
                "provider": "text_only_fallback",
                "provider_error": "UNSUPPORTED_PROVIDER_LANGUAGE",
                "message": (
                    "AI4Bharat IndicConformer ASR supports Indian languages (hi, gu, mr, bn, ta) only; "
                    "please use manual text input."
                ),
            }

        if not self.is_configured:
            return {
                "raw_transcript": "",
                "confidence": 0.0,
                "fallback_used": True,
                "provider": "text_only_fallback",
                "provider_error": "PROVIDER_NOT_CONFIGURED",
                "message": "AI4Bharat ASR endpoint not configured; please use manual text input.",
            }

        payload = {
            "language": lang,
            "audio_base64": base64.b64encode(audio_bytes).decode("ascii"),
        }
        try:
            data = self._post_json(payload)
            raw_transcript = data.get("transcript")
            if not isinstance(raw_transcript, str) or not raw_transcript.strip():
                raise ValueError("Empty or invalid transcript from provider")
            cleaned = raw_transcript.strip()
            if len(cleaned) > MAX_TRANSCRIPT_CHARS:
                raise ResponseTooLargeError("RESPONSE_TOO_LARGE")

            raw_conf = data.get("confidence", 0.85)
            if isinstance(raw_conf, bool):
                raise ValueError("Invalid boolean confidence")
            confidence = float(raw_conf)
            if not math.isfinite(confidence):
                raise ValueError("Non-finite confidence")

            return {
                "raw_transcript": cleaned,
                "confidence": max(0.0, min(1.0, confidence)),
                "fallback_used": False,
                "provider": "ai4bharat_asr",
                "provider_error": None,
                "message": "Transcription completed via AI4Bharat ASR.",
            }
        except ResponseTooLargeError:
            return {
                "raw_transcript": "",
                "confidence": 0.0,
                "fallback_used": True,
                "provider": "text_only_fallback",
                "provider_error": "RESPONSE_TOO_LARGE",
                "message": "AI4Bharat ASR response exceeded size limit; please use manual text input.",
            }
        except httpx.TimeoutException:
            return {
                "raw_transcript": "",
                "confidence": 0.0,
                "fallback_used": True,
                "provider": "text_only_fallback",
                "provider_error": "PROVIDER_TIMEOUT",
                "message": "AI4Bharat ASR timed out; please use manual text input.",
            }
        except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError, AttributeError):
            return {
                "raw_transcript": "",
                "confidence": 0.0,
                "fallback_used": True,
                "provider": "text_only_fallback",
                "provider_error": "PROVIDER_UNAVAILABLE",
                "message": "AI4Bharat ASR unavailable; please use manual text input.",
            }


class AI4BharatTranslationProvider(_BaseAI4BharatProvider):
    """AI4Bharat IndicTrans2 NMT adapter (<-> en and Indic pairs) with honest pass-through fallback."""

    def translate(self, text: str, source_lang: str, target_lang: str) -> dict[str, Any]:
        if source_lang == target_lang:
            return {
                "translated_text": text,
                "glossary_preserved": True,
                "fallback_used": False,
                "provider": "identity",
                "provider_error": None,
            }
        if not self.is_configured:
            return {
                "translated_text": text,
                "glossary_preserved": True,
                "fallback_used": True,
                "provider": "text_only_fallback",
                "provider_error": "PROVIDER_NOT_CONFIGURED",
            }
        if len(text) > MAX_TRANSLATION_INPUT_CHARS:
            return {
                "translated_text": text,
                "glossary_preserved": True,
                "fallback_used": True,
                "provider": "text_only_fallback",
                "provider_error": "INPUT_TOO_LARGE",
            }

        payload = {
            "text": text,
            "source_lang": source_lang,
            "target_lang": target_lang,
        }
        try:
            data = self._post_json(payload)
            translated = data.get("translated_text")
            if not isinstance(translated, str) or not translated.strip():
                raise ValueError("Empty or invalid translation from provider")
            cleaned = translated.strip()
            if len(cleaned) > MAX_TRANSCRIPT_CHARS:
                raise ResponseTooLargeError("RESPONSE_TOO_LARGE")
            return {
                "translated_text": cleaned,
                "glossary_preserved": True,
                "fallback_used": False,
                "provider": "ai4bharat_nmt",
                "provider_error": None,
            }
        except ResponseTooLargeError:
            return {
                "translated_text": text,
                "glossary_preserved": True,
                "fallback_used": True,
                "provider": "text_only_fallback",
                "provider_error": "RESPONSE_TOO_LARGE",
            }
        except httpx.TimeoutException:
            return {
                "translated_text": text,
                "glossary_preserved": True,
                "fallback_used": True,
                "provider": "text_only_fallback",
                "provider_error": "PROVIDER_TIMEOUT",
            }
        except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError, AttributeError):
            return {
                "translated_text": text,
                "glossary_preserved": True,
                "fallback_used": True,
                "provider": "text_only_fallback",
                "provider_error": "PROVIDER_UNAVAILABLE",
            }


class AI4BharatTTSProvider(_BaseAI4BharatProvider):
    """AI4Bharat Indic-TTS optional adapter (hi, gu, mr, bn, ta) with honest unavailable fallback."""

    def synthesize(self, text: str, lang: str) -> dict[str, Any]:
        if lang not in INDIC_TTS_LANGUAGES:
            return {
                "audio_base64": None,
                "tts_available": False,
                "fallback_used": True,
                "provider": "tts_unavailable",
                "provider_error": "UNSUPPORTED_PROVIDER_LANGUAGE",
            }
        if not self.is_configured:
            return {
                "audio_base64": None,
                "tts_available": False,
                "fallback_used": True,
                "provider": "tts_unavailable",
                "provider_error": "PROVIDER_NOT_CONFIGURED",
            }

        payload = {
            "text": text,
            "language": lang,
        }
        try:
            data = self._post_json(payload)
            audio_b64 = data.get("audio_base64")
            if not isinstance(audio_b64, str) or not audio_b64.strip():
                raise ValueError("Empty or invalid TTS audio from provider")
            cleaned = audio_b64.strip()
            base64.b64decode(cleaned, validate=True)
            return {
                "audio_base64": cleaned,
                "tts_available": True,
                "fallback_used": False,
                "provider": "ai4bharat_tts",
                "provider_error": None,
            }
        except ResponseTooLargeError:
            return {
                "audio_base64": None,
                "tts_available": False,
                "fallback_used": True,
                "provider": "tts_unavailable",
                "provider_error": "RESPONSE_TOO_LARGE",
            }
        except httpx.TimeoutException:
            return {
                "audio_base64": None,
                "tts_available": False,
                "fallback_used": True,
                "provider": "tts_unavailable",
                "provider_error": "PROVIDER_TIMEOUT",
            }
        except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError, AttributeError, binascii.Error):
            return {
                "audio_base64": None,
                "tts_available": False,
                "fallback_used": True,
                "provider": "tts_unavailable",
                "provider_error": "PROVIDER_UNAVAILABLE",
            }


def check_provider_readiness(
    *,
    endpoint_url: str,
    supported_languages: set[str],
    api_token: str = "",
    timeout_seconds: float = 2.0,
    probe: bool = False,
    http_client: httpx.Client | None = None,
) -> dict[str, Any]:
    """Return safe provider readiness metadata without exposing tokens or secret paths."""
    cleaned = endpoint_url.strip()
    if not cleaned:
        return {
            "configured": False,
            "status": "not_configured",
            "fallback_mode": True,
            "supported_languages": sorted(supported_languages),
        }

    parsed = urlsplit(cleaned)
    info: dict[str, Any] = {
        "configured": True,
        "scheme": parsed.scheme,
        "host": parsed.hostname,
        "status": "configured",
        "fallback_mode": False,
        "supported_languages": sorted(supported_languages),
    }
    if not probe:
        return info

    headers = {"Authorization": f"Bearer {api_token.strip()}"} if api_token.strip() else {}
    try:
        if http_client is not None:
            resp = http_client.get(cleaned, headers=headers, timeout=timeout_seconds)
        else:
            with httpx.Client(timeout=timeout_seconds) as client:
                resp = client.get(cleaned, headers=headers)
        info["reachable"] = resp.status_code < 500
        info["http_status"] = resp.status_code
        info["status"] = "ready" if resp.status_code < 500 else "unavailable"
    except httpx.TimeoutException:
        info["reachable"] = False
        info["status"] = "timeout"
    except httpx.HTTPError:
        info["reachable"] = False
        info["status"] = "unreachable"
    return info
