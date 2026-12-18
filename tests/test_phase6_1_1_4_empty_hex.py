"""Phase 6.1.1.4 Regression Tests: WHATWG Empty-Hex Numeric Hostname ('0x', '0X') Hotfix."""

import pytest

from backend.app.core.config import Settings


@pytest.mark.parametrize(
    "empty_hex_origin",
    [
        "https://0x",
        "https://0X",
        "https://example.0x",
        "https://example.0X",
        "https://0x.0x",
    ],
)
def test_production_cors_rejects_empty_hex_numeric_hosts(empty_hex_origin: str) -> None:
    with pytest.raises(ValueError):
        Settings(
            app_env="production",
            allowed_origins=[empty_hex_origin],
            database_url="postgresql://u:p@db:5432/regulens",
        )


@pytest.mark.parametrize(
    "valid_non_hex_dns",
    [
        "https://0xg",
        "https://example.0xg",
        "https://regulens.in",
    ],
)
def test_production_cors_preserves_non_hex_dns_labels(valid_non_hex_dns: str) -> None:
    cfg = Settings(
        app_env="production",
        allowed_origins=[valid_non_hex_dns],
        database_url="postgresql://u:p@db:5432/regulens",
    )
    assert cfg.allowed_origins == [valid_non_hex_dns]
