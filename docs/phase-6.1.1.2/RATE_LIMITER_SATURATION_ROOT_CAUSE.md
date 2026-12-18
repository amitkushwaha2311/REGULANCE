# RATE_LIMITER_SATURATION_ROOT_CAUSE.md — REGULENS (Phase 6.1.1.2)

**Date:** 18 December 2026  
**File:** `backend/app/core/security.py` (`ProcessLocalRateLimiter.check`)

## Root Cause
When `len(self._hits) >= self.max_keys` held after pruning expired entries, the Phase 6.1.1 implementation executed:
```python
while len(self._hits) >= self.max_keys:
    self._hits.popitem(last=False)
```
This evicted the oldest **active** client's sliding-window entry (`deque`), allowing a rate-limited client to regain its full request allowance simply by flooding the limiter with `max_keys` distinct client identifiers.
