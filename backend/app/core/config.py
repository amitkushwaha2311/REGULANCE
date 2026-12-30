"""Application settings loaded from environment variables with strict production safety validation."""

import ipaddress
import re
from typing import Literal
from urllib.parse import urlsplit

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_LOOPBACK_HOSTS = {"localhost", "127.0.0.1", "::1", "0.0.0.0"}
_DNS_LABEL_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?$")
# WHATWG URL standard treats decimal, octal, or 0x-hex (including empty '0x'/'0X') final labels as IPv4-like
_WHATWG_NUMERIC_LABEL_RE = re.compile(r"^(?:0[xX][0-9a-fA-F]*|[0-9]+)$")


def _parse_canonical_ipv4(host: str) -> ipaddress.IPv4Address | None:
    """Return IPv4Address only if host is strictly canonical dotted-quad without leading zeros."""
    parts = host.split(".")
    if len(parts) != 4:
        return None
    for part in parts:
        if not part.isdigit():
            return None
        if len(part) > 1 and part.startswith("0"):
            return None
    try:
        ip_obj = ipaddress.IPv4Address(host)
    except ValueError:
        return None
    return ip_obj if str(ip_obj) == host else None


def _is_valid_dns_hostname(host: str) -> bool:
    """Validate strict DNS hostname, rejecting WHATWG-style numeric/IPv4-like hosts."""
    if not host or len(host) > 253 or host.endswith(".") or ".." in host:
        return False
    labels = host.split(".")
    if not all(bool(_DNS_LABEL_RE.match(lbl)) for lbl in labels):
        return False
    # Reject if rightmost label is decimal/octal/0x-hex (browsers attempt IPv4 normalization)
    if _WHATWG_NUMERIC_LABEL_RE.match(labels[-1]):
        return False
    # Reject if every label is numeric/hex-like
    if all(_WHATWG_NUMERIC_LABEL_RE.match(lbl) for lbl in labels):
        return False
    return True


def validate_production_origin(origin: str, *, allow_local_in_prod: bool) -> None:
    """Strictly validate a production CORS origin (scheme, canonical IP/DNS host, port, no credentials/paths)."""
    if not origin or any(ch.isspace() for ch in origin):
        raise ValueError(f"Invalid production origin (empty or whitespace): '{origin}'.")
    if "*" in origin:
        raise ValueError("Production requires explicit non-wildcard ALLOWED_ORIGINS.")

    try:
        parsed = urlsplit(origin)
    except ValueError as exc:
        raise ValueError(f"Malformed production origin '{origin}': {exc}") from exc

    if parsed.username is not None or parsed.password is not None or "@" in parsed.netloc:
        raise ValueError(f"Production origin must not contain credentials: '{origin}'.")

    if parsed.path != "" or parsed.query != "" or parsed.fragment != "":
        raise ValueError(f"Production origin must not contain path, query, or fragment: '{origin}'.")

    # Validate explicit port syntax and 1..65535 range
    netloc = parsed.netloc
    is_bracketed_ipv6 = netloc.startswith("[")
    if is_bracketed_ipv6:
        if "]" not in netloc:
            raise ValueError(f"Malformed IPv6 origin: '{origin}'.")
        _, _, rest = netloc.partition("]")
        if rest:
            if not rest.startswith(":") or not rest[1:].isdigit():
                raise ValueError(f"Invalid port in production origin: '{origin}'.")
    elif ":" in netloc:
        _, _, port_str = netloc.partition(":")
        if not port_str.isdigit():
            raise ValueError(f"Invalid port in production origin: '{origin}'.")

    try:
        port = parsed.port
    except ValueError as exc:
        raise ValueError(f"Invalid port in production origin '{origin}': {exc}") from exc
    if port is not None and not (1 <= port <= 65535):
        raise ValueError(f"Port out of range (1-65535) in production origin: '{origin}'.")

    host = (parsed.hostname or "").lower()
    if not host:
        raise ValueError(f"Missing hostname in production origin: '{origin}'.")

    ip_obj: ipaddress.IPv4Address | ipaddress.IPv6Address | None = None
    if is_bracketed_ipv6:
        try:
            ip_obj = ipaddress.IPv6Address(host)
        except ValueError as exc:
            raise ValueError(f"Invalid IPv6 address in production origin: '{origin}'.") from exc
    else:
        ip_obj = _parse_canonical_ipv4(host)
        if ip_obj is None and not _is_valid_dns_hostname(host):
            raise ValueError(f"Invalid or noncanonical numeric hostname in production origin: '{origin}'.")

    is_local = host in _LOOPBACK_HOSTS
    if ip_obj is not None and (ip_obj.is_loopback or ip_obj.is_unspecified):
        is_local = True

    if is_local and not allow_local_in_prod:
        raise ValueError(
            f"Production rejects local/loopback origin '{origin}' unless ALLOW_LOCAL_ORIGINS_IN_PRODUCTION=true."
        )

    if parsed.scheme != "https" and not (is_local and allow_local_in_prod and parsed.scheme == "http"):
        raise ValueError(f"Production requires HTTPS origins (got '{origin}').")


def validate_provider_endpoint_url(url: str, *, app_env: str, allow_local_in_prod: bool, name: str) -> None:
    """Validate optional AI4Bharat HTTP endpoint URLs without exposing credentials."""
    cleaned = url.strip()
    if not cleaned:
        return
    if any(ch.isspace() for ch in cleaned):
        raise ValueError(f"{name} must not contain whitespace.")
    parsed = urlsplit(cleaned)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError(f"{name} must use http:// or https:// scheme.")
    if parsed.username is not None or parsed.password is not None or "@" in parsed.netloc:
        raise ValueError(f"{name} must not embed credentials in URL.")
    if parsed.query or parsed.fragment:
        raise ValueError(f"{name} must not include query parameters or fragments.")
    host = (parsed.hostname or "").lower()
    if not host:
        raise ValueError(f"{name} must include a valid hostname.")
    is_local = host in _LOOPBACK_HOSTS
    if app_env == "production" and parsed.scheme != "https" and not (is_local and allow_local_in_prod):
        raise ValueError(f"Production requires HTTPS for {name}.")


class Settings(BaseSettings):
    """Runtime configuration for REGULENS backend."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: Literal["development", "staging", "production"] = "development"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    database_url: str = "sqlite:///./regulens.db"
    sqlite_persistent_mode: bool = False
    eval_date_default: str = "2026-12-17"
    rule_engine_version: str = "1.0.0"
    product_category_version: str = "2026.1"

    allowed_origins: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]
    allow_local_origins_in_production: bool = False
    trusted_proxy_hosts: list[str] = []
    rate_limit_rpm: int = 60

    max_doc_upload_bytes: int = 5 * 1024 * 1024  # 5 MB
    max_audio_upload_bytes: int = 10 * 1024 * 1024  # 10 MB

    ai4bharat_asr_url: str = ""
    ai4bharat_nmt_url: str = ""
    ai4bharat_tts_url: str = ""
    ai4bharat_api_token: str = ""
    ai4bharat_timeout_seconds: float = 5.0
    ai4bharat_max_response_bytes: int = 2 * 1024 * 1024  # 2 MB
    pdf_unicode_font_path: str = ""

    @model_validator(mode="after")
    def validate_production_safety(self) -> "Settings":
        """Validate proxy CIDRs, rate limits, DB URLs, and reject unsafe production defaults."""
        if self.rate_limit_rpm < 1:
            raise ValueError("RATE_LIMIT_RPM must be >= 1.")
        if not (0.1 <= self.ai4bharat_timeout_seconds <= 60.0):
            raise ValueError("AI4BHARAT_TIMEOUT_SECONDS must be between 0.1 and 60.0.")
        if self.ai4bharat_max_response_bytes < 1024:
            raise ValueError("AI4BHARAT_MAX_RESPONSE_BYTES must be >= 1024.")

        for env_name, endpoint_val in (
            ("AI4BHARAT_ASR_URL", self.ai4bharat_asr_url),
            ("AI4BHARAT_NMT_URL", self.ai4bharat_nmt_url),
            ("AI4BHARAT_TTS_URL", self.ai4bharat_tts_url),
        ):
            validate_provider_endpoint_url(
                endpoint_val,
                app_env=self.app_env,
                allow_local_in_prod=self.allow_local_origins_in_production,
                name=env_name,
            )

        for entry in self.trusted_proxy_hosts:
            try:
                ipaddress.ip_network(entry, strict=False)
            except ValueError as exc:
                raise ValueError(f"Invalid TRUSTED_PROXY_HOSTS entry '{entry}': {exc}") from exc

        db_lower = self.database_url.strip().lower()
        is_sqlite = db_lower.startswith("sqlite:")
        is_postgres = db_lower.startswith(("postgresql://", "postgresql+psycopg://", "postgresql+asyncpg://"))
        if not (is_sqlite or is_postgres):
            raise ValueError("DATABASE_URL must use sqlite: or postgresql:// scheme.")

        if self.app_env == "production":
            if not self.allowed_origins:
                raise ValueError("Production requires explicit non-wildcard ALLOWED_ORIGINS.")
            for origin in self.allowed_origins:
                validate_production_origin(
                    origin,
                    allow_local_in_prod=self.allow_local_origins_in_production,
                )

            if self.log_level == "DEBUG":
                raise ValueError("Production must not use DEBUG log level.")
            if is_sqlite:
                if ":memory:" in db_lower:
                    raise ValueError("Production cannot use in-memory SQLite.")
                if not self.sqlite_persistent_mode:
                    raise ValueError(
                        "Production SQLite requires SQLITE_PERSISTENT_MODE=true on verified persistent storage, "
                        "or use PostgreSQL (DATABASE_URL=postgresql://...)."
                    )
        return self


settings = Settings()
