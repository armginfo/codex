# rate_limit.py: thread-safe, bounded in-process token buckets
import time
from dataclasses import dataclass, field
from threading import Lock

@dataclass
class TokenBucket:
    capacity: float
    refill_per_second: float
    _tokens: float = 0.0
    _last_refill: float = 0.0
    _last_seen: float = 0.0
    _lock: Lock = field(default_factory=Lock, repr=False)

    def __post_init__(self) -> None:
        now = time.monotonic()
        self._tokens = self.capacity
        self._last_refill = now
        self._last_seen = now

    def take(self, n: float = 1.0) -> bool:
        if n <= 0:
            raise ValueError("token count must be positive")
        with self._lock:
            now = time.monotonic()
            elapsed = now - self._last_refill
            self._tokens = min(
                self.capacity,
                self._tokens + elapsed * self.refill_per_second,
            )
            self._last_refill = now
            self._last_seen = now
            if self._tokens >= n:
                self._tokens -= n
                return True
            return False

    def stale_at(self, cutoff: float) -> bool:
        with self._lock:
            return self._last_seen < cutoff

USER_BUCKETS: dict[str, TokenBucket] = {}
REGISTRY_LOCK = Lock()
MAX_BUCKETS = 10_000
STALE_AFTER_SECONDS = 3_600

def acquire_for_user(user_id: str) -> bool:
    now = time.monotonic()
    with REGISTRY_LOCK:
        bucket = USER_BUCKETS.get(user_id)
        if bucket is None:
            # Bound memory under identifier-churn attacks. Eviction removes only
            # idle buckets; if the active registry is full, fail closed.
            cutoff = now - STALE_AFTER_SECONDS
            stale = [
                key for key, candidate in USER_BUCKETS.items()
                if candidate.stale_at(cutoff)
            ]
            for key in stale:
                USER_BUCKETS.pop(key, None)
            if len(USER_BUCKETS) >= MAX_BUCKETS:
                return False
            bucket = TokenBucket(capacity=10, refill_per_second=0.05)
            USER_BUCKETS[user_id] = bucket
    return bucket.take()
