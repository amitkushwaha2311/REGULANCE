# RATE_LIMITER_FAIL_CLOSED_DESIGN.md — REGULENS (Phase 6.1.1.2)

**Date:** 18 December 2026  
**Implementation:** `backend/app/core/security.py` (`ProcessLocalRateLimiter`)

## Fail-Closed Saturation Policy
1. Periodic expired-key cleanup runs every `cleanup_interval_seconds` (injectable `now` for deterministic testing).
2. Existing tracked clients (`client_key in self._hits`) always retain their sliding window and counters—never reset or evicted.
3. When a new `client_key` arrives and `len(self._hits) >= self.max_keys`:
   - Immediately prune expired entries first.
   - If `len(self._hits) >= self.max_keys` remains true, **do not evict any active client** and **do not allocate a new entry**.
   - Return `(False, retry_after)` where `retry_after` is computed from the earliest active window expiration (`_saturation_retry_after_locked`), producing HTTP `429` + `Retry-After` at the middleware layer.
4. Once expired entries are pruned, new clients are admitted into the freed capacity.
5. Thread safety is preserved via `self._lock`, and memory remains strictly bounded by `max_keys`.
