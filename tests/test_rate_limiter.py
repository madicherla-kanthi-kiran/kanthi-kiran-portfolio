"""Comprehensive tests for projects/rate-limiter/limiter.py."""

from __future__ import annotations

import importlib.util
import os
import pytest

_LIM_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "projects", "rate-limiter", "limiter.py")
)
_SPEC = importlib.util.spec_from_file_location("rate_limiter_limiter", _LIM_PATH)
limiter = importlib.util.module_from_spec(_SPEC)
assert _SPEC and _SPEC.loader
_SPEC.loader.exec_module(limiter)


class FakeClock:
    def __init__(self, start: float = 0.0) -> None:
        self.now = start

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


def test_token_bucket_refill_and_alias():
    clock = FakeClock()
    tb = limiter.RateLimiter(rate=2.0, capacity=3, clock_fn=clock)
    assert limiter.RateLimiter is limiter.TokenBucket
    assert [tb.allow() for _ in range(4)] == [True, True, True, False]
    clock.advance(1.0)
    assert [tb.allow() for _ in range(3)] == [True, True, False]


def test_sliding_window_log_exact_eviction():
    clock = FakeClock(10.0)
    sw = limiter.SlidingWindowLog(max_requests=2, window_seconds=5.0, clock_fn=clock)
    assert sw.allow() is True
    clock.advance(2.0)
    assert sw.allow() is True
    assert sw.allow() is False
    clock.advance(3.0)  # t=15.0 -> first request at t=10.0 expires
    assert sw.allow() is True
    assert sw.allow() is False


def test_leaky_bucket_drain_and_burst_cap():
    clock = FakeClock()
    lb = limiter.LeakyBucket(leak_rate=1.0, capacity=2.0, clock_fn=clock)
    assert lb.allow(1.0) is True
    assert lb.allow(1.0) is True
    assert lb.allow(1.0) is False
    clock.advance(1.5)
    assert lb.allow(1.0) is True
    assert lb.allow(1.0) is False


def test_circuit_breaker_state_transitions():
    clock = FakeClock()
    cb = limiter.CircuitBreaker(failure_threshold=2, recovery_timeout=10.0, half_open_max_calls=1, clock_fn=clock)
    assert cb.state == "CLOSED"

    def fail():
        raise ValueError("downstream error")

    with pytest.raises(ValueError):
        cb.call(fail)
    assert cb.state == "CLOSED"

    with pytest.raises(ValueError):
        cb.call(fail)
    assert cb.state == "OPEN"

    with pytest.raises(limiter.CircuitOpenError):
        cb.call(lambda: "ok")

    clock.advance(10.0)
    assert cb.state == "HALF_OPEN"
    assert cb.call(lambda: "recovered") == "recovered"
    assert cb.state == "CLOSED"


def test_circuit_breaker_half_open_failure_reopens():
    clock = FakeClock()
    cb = limiter.CircuitBreaker(failure_threshold=1, recovery_timeout=5.0, clock_fn=clock)
    cb.record_failure()
    assert cb.state == "OPEN"
    clock.advance(5.0)
    assert cb.state == "HALF_OPEN"
    cb.record_failure()
    assert cb.state == "OPEN"


def test_tenant_limiter_store_ttl_eviction():
    clock = FakeClock()
    store = limiter.TenantLimiterStore(
        factory=lambda: limiter.TokenBucket(rate=0, capacity=2, clock_fn=clock),
        ttl_seconds=60.0,
        clock_fn=clock,
    )
    assert store.allow("tenant_a") is True
    assert store.allow("tenant_a") is True
    assert store.allow("tenant_a") is False
    assert store.allow("tenant_b") is True
    assert len(store) == 2

    clock.advance(61.0)
    evicted = store.evict_expired()
    assert evicted == 2
    assert len(store) == 0
    assert store.allow("tenant_a") is True
