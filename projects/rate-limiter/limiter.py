"""Production-grade rate limiting primitives, circuit breaker, and TTL tenant store."""

from __future__ import annotations

import time
from collections import deque
from typing import Callable, Generic, TypeVar

T = TypeVar("T")


class CircuitOpenError(RuntimeError):
    """Raised when an operation is rejected because the circuit breaker is OPEN."""


class TokenBucket:
    """Token bucket rate limiter with injectable monotonic clock."""

    def __init__(
        self,
        rate: float,
        capacity: float,
        clock_fn: Callable[[], float] = time.monotonic,
    ) -> None:
        if rate < 0:
            raise ValueError("rate must be >= 0")
        if capacity <= 0:
            raise ValueError("capacity must be > 0")
        self.rate = float(rate)
        self.capacity = float(capacity)
        self.clock_fn = clock_fn
        self.tokens = float(capacity)
        self.updated = float(clock_fn())

    def allow(self, cost: float = 1) -> bool:
        """Consume cost tokens if available, returning True if permitted."""
        if cost < 0:
            raise ValueError("cost must be >= 0")
        now = float(self.clock_fn())
        elapsed = max(0.0, now - self.updated)
        self.tokens = min(self.capacity, self.tokens + elapsed * self.rate)
        self.updated = now
        if self.tokens >= cost:
            self.tokens -= cost
            return True
        return False


RateLimiter = TokenBucket


class SlidingWindowLog:
    """Exact sliding-window request log rate limiter."""

    def __init__(
        self,
        max_requests: int,
        window_seconds: float,
        clock_fn: Callable[[], float] = time.monotonic,
    ) -> None:
        if isinstance(max_requests, bool) or not isinstance(max_requests, int) or max_requests < 1:
            raise ValueError("max_requests must be an integer >= 1")
        if window_seconds <= 0:
            raise ValueError("window_seconds must be > 0")
        self.max_requests = max_requests
        self.window_seconds = float(window_seconds)
        self.clock_fn = clock_fn
        self._timestamps: deque[float] = deque()

    def allow(self) -> bool:
        """Record request if under max_requests within the trailing window."""
        now = float(self.clock_fn())
        cutoff = now - self.window_seconds
        while self._timestamps and self._timestamps[0] <= cutoff:
            self._timestamps.popleft()
        if len(self._timestamps) < self.max_requests:
            self._timestamps.append(now)
            return True
        return False


class LeakyBucket:
    """Leaky bucket traffic shaper enforcing bounded queue capacity and constant drain rate."""

    def __init__(
        self,
        leak_rate: float,
        capacity: float,
        clock_fn: Callable[[], float] = time.monotonic,
    ) -> None:
        if leak_rate < 0:
            raise ValueError("leak_rate must be >= 0")
        if capacity <= 0:
            raise ValueError("capacity must be > 0")
        self.leak_rate = float(leak_rate)
        self.capacity = float(capacity)
        self.clock_fn = clock_fn
        self.water = 0.0
        self.updated = float(clock_fn())

    def allow(self, cost: float = 1) -> bool:
        """Add cost units to the bucket if capacity is not exceeded after leaking."""
        if cost < 0:
            raise ValueError("cost must be >= 0")
        now = float(self.clock_fn())
        elapsed = max(0.0, now - self.updated)
        self.water = max(0.0, self.water - elapsed * self.leak_rate)
        self.updated = now
        if self.water + cost <= self.capacity:
            self.water += cost
            return True
        return False


class CircuitBreaker:
    """Three-state circuit breaker (CLOSED -> OPEN -> HALF_OPEN) with injectable clock."""

    CLOSED = "CLOSED"
    OPEN = "OPEN"
    HALF_OPEN = "HALF_OPEN"

    def __init__(
        self,
        failure_threshold: int = 5,
        recovery_timeout: float = 30.0,
        half_open_max_calls: int = 1,
        clock_fn: Callable[[], float] = time.monotonic,
    ) -> None:
        if isinstance(failure_threshold, bool) or not isinstance(failure_threshold, int) or failure_threshold < 1:
            raise ValueError("failure_threshold must be an integer >= 1")
        if recovery_timeout <= 0:
            raise ValueError("recovery_timeout must be > 0")
        if isinstance(half_open_max_calls, bool) or not isinstance(half_open_max_calls, int) or half_open_max_calls < 1:
            raise ValueError("half_open_max_calls must be an integer >= 1")

        self.failure_threshold = failure_threshold
        self.recovery_timeout = float(recovery_timeout)
        self.half_open_max_calls = half_open_max_calls
        self.clock_fn = clock_fn

        self._state = self.CLOSED
        self._failures = 0
        self._opened_at = 0.0
        self._half_open_calls = 0

    @property
    def state(self) -> str:
        """Current circuit breaker state, promoting OPEN to HALF_OPEN after recovery_timeout."""
        if self._state == self.OPEN:
            now = float(self.clock_fn())
            if now - self._opened_at >= self.recovery_timeout:
                self._state = self.HALF_OPEN
                self._half_open_calls = 0
        return self._state

    def allow_request(self) -> bool:
        """Return True if a call is permitted under the current circuit state."""
        current = self.state
        if current == self.CLOSED:
            return True
        if current == self.HALF_OPEN:
            if self._half_open_calls < self.half_open_max_calls:
                self._half_open_calls += 1
                return True
            return False
        return False

    def record_success(self) -> None:
        """Record a successful call, closing the circuit if half-open."""
        self._failures = 0
        self._half_open_calls = 0
        self._state = self.CLOSED

    def record_failure(self) -> None:
        """Record a failed call, opening the circuit when threshold is reached or in HALF_OPEN."""
        current = self.state
        if current == self.HALF_OPEN:
            self._state = self.OPEN
            self._opened_at = float(self.clock_fn())
            self._half_open_calls = 0
            return

        self._failures += 1
        if self._failures >= self.failure_threshold:
            self._state = self.OPEN
            self._opened_at = float(self.clock_fn())

    def call(self, fn: Callable, *args, **kwargs):
        """Execute fn guarded by the circuit breaker."""
        if not self.allow_request():
            raise CircuitOpenError("Circuit breaker is OPEN")
        try:
            result = fn(*args, **kwargs)
        except Exception:
            self.record_failure()
            raise
        self.record_success()
        return result


class TenantLimiterStore(Generic[T]):
    """In-memory per-tenant limiter registry with idle TTL eviction."""

    def __init__(
        self,
        factory: Callable[[], T],
        ttl_seconds: float = 300.0,
        clock_fn: Callable[[], float] = time.monotonic,
    ) -> None:
        if ttl_seconds <= 0:
            raise ValueError("ttl_seconds must be > 0")
        self.factory = factory
        self.ttl_seconds = float(ttl_seconds)
        self.clock_fn = clock_fn
        self._entries: dict[str, tuple[T, float]] = {}

    def evict_expired(self) -> int:
        """Remove all tenant limiters idle for >= ttl_seconds and return eviction count."""
        now = float(self.clock_fn())
        expired = [tid for tid, (_, last_seen) in self._entries.items() if now - last_seen >= self.ttl_seconds]
        for tid in expired:
            del self._entries[tid]
        return len(expired)

    def get(self, tenant_id: str) -> T:
        """Retrieve or create the limiter instance for tenant_id, refreshing its TTL."""
        if not isinstance(tenant_id, str) or not tenant_id.strip():
            raise ValueError("tenant_id must be a non-empty string")
        self.evict_expired()
        now = float(self.clock_fn())
        if tenant_id in self._entries:
            limiter, _ = self._entries[tenant_id]
        else:
            limiter = self.factory()
        self._entries[tenant_id] = (limiter, now)
        return limiter

    def allow(self, tenant_id: str, *args, **kwargs) -> bool:
        """Delegate allow() check to the limiter assigned to tenant_id."""
        limiter = self.get(tenant_id)
        return limiter.allow(*args, **kwargs)

    def __len__(self) -> int:
        return len(self._entries)

    def __contains__(self, tenant_id: object) -> bool:
        return tenant_id in self._entries


if __name__ == "__main__":
    limiter = RateLimiter(rate=2, capacity=3)
    print([limiter.allow() for _ in range(5)])
