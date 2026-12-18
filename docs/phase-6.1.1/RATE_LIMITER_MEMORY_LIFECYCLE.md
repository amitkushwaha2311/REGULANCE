# RATE_LIMITER_MEMORY_LIFECYCLE.md — REGULENS (Phase 6.1.1)

**Date:** 18 December 2026  
**Implementation:** `backend/app/core/security.py` (`ProcessLocalRateLimiter`)

- **Bounded Storage:** Tracks client windows in an `OrderedDict[str, deque[float]]` capped at `max_keys` (default `10,000`).
- **Periodic Expiry:** Sweeps all expired keys (empty deques after pruning `<= cutoff`) every `cleanup_interval_seconds` (default `60s`) using `now` (injectable for deterministic testing).
- **Capacity Saturation Behaviour:** When `len(_hits) >= max_keys` and a new client arrives, runs an immediate expired-key sweep; if still at capacity, evicts the least-recently-used entry (`popitem(last=False)`) so memory stays strictly bounded without disabling rate limiting.
- **Compatibility:** Thread-safe (`threading.Lock`), preserves `(allowed, retry_after_seconds)` contract and `resolve_client_ip`.
