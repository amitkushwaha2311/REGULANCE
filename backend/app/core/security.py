"""Trusted proxy resolution and fail-closed bounded process-local sliding-window rate limiting."""

import ipaddress
import threading
import time
from collections import OrderedDict, deque


def is_trusted_proxy(remote_host: str, trusted_proxy_hosts: list[str]) -> bool:
    """Return True only if remote_host is a valid IP within configured trusted_proxy_hosts."""
    if not trusted_proxy_hosts or not remote_host:
        return False
    try:
        ip_obj = ipaddress.ip_address(remote_host)
    except ValueError:
        return False
    for cidr in trusted_proxy_hosts:
        if ip_obj in ipaddress.ip_network(cidr, strict=False):
            return True
    return False


def resolve_client_ip(
    remote_host: str,
    x_forwarded_for: str | None,
    trusted_proxy_hosts: list[str],
) -> tuple[str, bool]:
    """Resolve client IP safely.

    Returns (resolved_ip, spoof_attempt_ignored).
    Only trusts X-Forwarded-For when remote_host is in trusted_proxy_hosts.
    """
    if x_forwarded_for:
        if is_trusted_proxy(remote_host, trusted_proxy_hosts):
            candidate = x_forwarded_for.split(",")[0].strip()
            try:
                ipaddress.ip_address(candidate)
                return candidate, False
            except ValueError:
                return remote_host, True
        return remote_host, True
    return remote_host or "unknown", False


class ProcessLocalRateLimiter:
    """Thread-safe, fail-closed, bounded, process-local 60-second sliding-window rate limiter.

    Expires inactive client keys periodically and caps total tracked keys at `max_keys`.
    On saturation (all `max_keys` slots hold active windows), new unknown clients are
    rejected fail-closed with HTTP 429 + Retry-After without evicting or resetting
    any active client's window.
    """

    def __init__(
        self,
        rpm: int = 60,
        window_seconds: int = 60,
        max_keys: int = 10_000,
        cleanup_interval_seconds: int = 60,
    ) -> None:
        self.rpm = max(1, rpm)
        self.window_seconds = window_seconds
        self.max_keys = max(1, max_keys)
        self.cleanup_interval_seconds = max(1, cleanup_interval_seconds)
        self._hits: OrderedDict[str, deque[float]] = OrderedDict()
        self._lock = threading.Lock()
        self._last_cleanup: float | None = None

    def _prune_expired_locked(self, cutoff: float) -> None:
        expired_keys: list[str] = []
        for key, q in self._hits.items():
            while q and q[0] <= cutoff:
                q.popleft()
            if not q:
                expired_keys.append(key)
        for key in expired_keys:
            del self._hits[key]

    def _saturation_retry_after_locked(self, ts: float) -> int:
        if not self._hits:
            return 1
        earliest_ts = min(q[0] for q in self._hits.values() if q)
        return max(1, int(self.window_seconds - (ts - earliest_ts)) + 1)

    def active_key_count(self) -> int:
        with self._lock:
            return len(self._hits)

    def check(self, client_key: str, now: float | None = None) -> tuple[bool, int]:
        """Return (allowed, retry_after_seconds)."""
        ts = now if now is not None else time.monotonic()
        cutoff = ts - self.window_seconds
        with self._lock:
            if self._last_cleanup is None or (ts - self._last_cleanup) >= self.cleanup_interval_seconds:
                self._prune_expired_locked(cutoff)
                self._last_cleanup = ts

            q = self._hits.get(client_key)
            if q is not None:
                while q and q[0] <= cutoff:
                    q.popleft()
                self._hits.move_to_end(client_key)
            else:
                if len(self._hits) >= self.max_keys:
                    self._prune_expired_locked(cutoff)
                if len(self._hits) >= self.max_keys:
                    # Fail closed: never evict an active client window; reject new key with Retry-After
                    return False, self._saturation_retry_after_locked(ts)
                q = deque()
                self._hits[client_key] = q

            if len(q) >= self.rpm:
                retry_after = max(1, int(self.window_seconds - (ts - q[0])) + 1)
                return False, retry_after
            q.append(ts)
            return True, 0
