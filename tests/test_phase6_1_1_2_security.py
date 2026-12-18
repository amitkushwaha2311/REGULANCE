"""Phase 6.1.1.2 Regression Tests: Fail-Closed Rate-Limiter Saturation & Strict Production CORS."""

from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from backend.app.core.config import Settings
from backend.app.core.security import ProcessLocalRateLimiter
from backend.app.db.seed import init_db_and_seed
from backend.app.db.session import create_db_engine, get_db
from backend.app.main import create_app


# --- Remediation A: Fail-Closed Rate Limiter Saturation Tests ---

def test_saturation_does_not_evict_or_reset_active_client() -> None:
    limiter = ProcessLocalRateLimiter(rpm=2, window_seconds=60, max_keys=3, cleanup_interval_seconds=60)

    # 1. Existing client uses its full allowance (2/2) at t=10
    assert limiter.check("victim", now=10.0) == (True, 0)
    assert limiter.check("victim", now=11.0) == (True, 0)
    allowed, retry = limiter.check("victim", now=12.0)
    assert allowed is False and retry >= 58

    # 2. Other distinct clients fill remaining storage slots (max_keys=3)
    assert limiter.check("other_1", now=15.0) == (True, 0)
    assert limiter.check("other_2", now=16.0) == (True, 0)
    assert limiter.active_key_count() == 3

    # 3. Flooding with new distinct keys MUST fail closed without evicting "victim"
    for i in range(20):
        sat_allowed, sat_retry = limiter.check(f"attacker_{i}", now=20.0)
        assert sat_allowed is False
        assert sat_retry >= 1
    assert limiter.active_key_count() == 3

    # 4. "victim" MUST still be rate-limited (counter NOT reset by flood!)
    still_allowed, _ = limiter.check("victim", now=25.0)
    assert still_allowed is False


def test_saturation_prunes_expired_and_admits_new_while_keeping_active() -> None:
    limiter = ProcessLocalRateLimiter(rpm=2, window_seconds=60, max_keys=2, cleanup_interval_seconds=60)

    # Fill 2 slots at t=0 and t=40
    assert limiter.check("old_client", now=0.0) == (True, 0)
    assert limiter.check("active_client", now=40.0) == (True, 0)
    assert limiter.active_key_count() == 2

    # At t=61, old_client (t=0) is expired, active_client (t=40) is still active (1/2 used)
    assert limiter.check("new_client", now=61.0) == (True, 0)
    assert limiter.active_key_count() == 2

    # active_client retained its counter (1 used -> 1 remaining -> then blocked)
    assert limiter.check("active_client", now=62.0) == (True, 0)
    assert limiter.check("active_client", now=63.0)[0] is False


def test_saturation_http_429_and_retry_after(tmp_path) -> None:
    eng = create_db_engine(f"sqlite:///{tmp_path / 'sat_api.db'}")
    TS = sessionmaker(bind=eng, expire_on_commit=False)
    with TS() as db:
        init_db_and_seed(eng, db)

    app = create_app(rate_limit_rpm=2, trusted_proxy_hosts=["10.0.0.0/8"])
    app.dependency_overrides[get_db] = lambda: TS()

    with TestClient(app) as c:
        assert c.get("/api/v1/sources").status_code == 200
        assert c.get("/api/v1/sources").status_code == 200
        r = c.get("/api/v1/sources")
        assert r.status_code == 429
        assert int(r.headers["Retry-After"]) >= 1
    eng.dispose()


def test_rate_limiter_concurrent_access_bounded_and_safe() -> None:
    limiter = ProcessLocalRateLimiter(rpm=5, window_seconds=60, max_keys=10, cleanup_interval_seconds=60)

    def worker(idx: int) -> bool:
        allowed, _ = limiter.check(f"client_{idx % 25}", now=100.0)
        return allowed

    with ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(worker, range(100)))

    assert len(results) == 100
    assert limiter.active_key_count() <= 10


# --- Remediation B: Strict Production CORS Origin Validation Tests ---

@pytest.mark.parametrize(
    "bad_origin",
    [
        "https://user:pass@example.com",
        "https://@example.com",
        "https://:@example.com",
        "https://example.com:bad",
        "https://example.com:",
        "https://example.com:0",
        "https://example.com:65536",
        "https://example.com:99999",
        "https://[::1",
        "https://invalid..host.com",
        "http://example.com",
        "https://example.com/api",
        "https://example.com?x=1",
        "https://example.com#frag",
        " https://example.com",
        "*",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "https://[::1]:3000",
    ],
)
def test_production_cors_rejects_invalid_origins(bad_origin: str) -> None:
    with pytest.raises(ValueError):
        Settings(
            app_env="production",
            allowed_origins=[bad_origin],
            database_url="postgresql://u:p@db:5432/regulens",
        )


def test_production_cors_valid_port_ipv6_and_dev_behavior() -> None:
    ok_port = Settings(
        app_env="production",
        allowed_origins=["https://regulens.in:8443"],
        database_url="postgresql://u:p@db:5432/regulens",
    )
    assert ok_port.allowed_origins == ["https://regulens.in:8443"]

    ok_ipv6 = Settings(
        app_env="production",
        allowed_origins=["https://[2001:db8::1]:8443"],
        database_url="postgresql://u:p@db:5432/regulens",
    )
    assert ok_ipv6.allowed_origins == ["https://[2001:db8::1]:8443"]

    # Empty rejected
    with pytest.raises(ValueError):
        Settings(app_env="production", allowed_origins=[], database_url="postgresql://u:p@db:5432/regulens")

    # Dev localhost remains functional
    dev = Settings(app_env="development")
    assert "http://localhost:3000" in dev.allowed_origins
