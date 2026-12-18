"""Phase 6.1.1.3 Regression Tests: Strict CORS Numeric Host Canonicalization & DNS Safety."""

import pytest

from backend.app.core.config import Settings


@pytest.mark.parametrize(
    "numeric_bypass_origin",
    [
        "https://127.1",
        "https://127.0.1",
        "https://2130706433",
        "https://0177.0.0.1",
        "https://0177.0.0.01",
        "https://0x7f000001",
        "https://0x7f.0.0.1",
        "https://127.0.0.0x1",
        "https://1.2.3.999",
        "https://999.999.999.999",
        "https://0.0.0.0",
        "https://127.0.0.1",
        "https://[::1]",
        "https://[::]",
    ],
)
def test_production_cors_rejects_numeric_ipv4_bypasses_and_loopback(numeric_bypass_origin: str) -> None:
    with pytest.raises(ValueError):
        Settings(
            app_env="production",
            allowed_origins=[numeric_bypass_origin],
            database_url="postgresql://u:p@db:5432/regulens",
        )


@pytest.mark.parametrize(
    "valid_origin",
    [
        "https://regulens.in",
        "https://api.regulens.in",
        "https://example.org",
        "https://api2.regulens.in",
        "https://v1-2026.portal.regulens.org:8443",
        "https://203.0.113.10",
        "https://203.0.113.10:8443",
        "https://[2001:db8::1]",
        "https://[2001:db8::1]:8443",
    ],
)
def test_production_cors_accepts_legitimate_dns_and_canonical_public_ips(valid_origin: str) -> None:
    cfg = Settings(
        app_env="production",
        allowed_origins=[valid_origin],
        database_url="postgresql://u:p@db:5432/regulens",
    )
    assert cfg.allowed_origins == [valid_origin]


def test_production_cors_opt_in_and_dev_behavior_preserved() -> None:
    opt_in = Settings(
        app_env="production",
        allowed_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
        allow_local_origins_in_production=True,
        database_url="postgresql://u:p@db:5432/regulens",
    )
    assert opt_in.allow_local_origins_in_production is True

    dev = Settings(app_env="development")
    assert "http://localhost:3000" in dev.allowed_origins
