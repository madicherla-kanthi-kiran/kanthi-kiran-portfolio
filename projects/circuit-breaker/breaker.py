"""Thread-safe circuit breaker with a sliding-window failure rate.

States
------
CLOSED    Calls pass through. Outcomes are recorded in a bounded sliding
          window; once at least ``min_calls`` outcomes exist and the failure
          rate reaches ``failure_rate``, the breaker trips OPEN.
OPEN      Calls fail fast with :class:`CircuitOpenError` (or return the
          fallback) without touching the downstream service, until
          ``reset_timeout`` seconds have passed.
HALF_OPEN A limited number of probe calls are let through. ``success_threshold``
          consecutive probe successes close the breaker; any probe failure
          re-opens it immediately and restarts the timeout.

The clock is injectable so every transition is deterministically testable
without sleeping. Only the standard library is used.
"""
from __future__ import annotations

import threading
import time
from collections import deque
from typing import Any, Callable, Optional, TypeVar

T = TypeVar("T")

CLOSED, OPEN, HALF_OPEN = "CLOSED", "OPEN", "HALF_OPEN"


class CircuitOpenError(RuntimeError):
    """Raised when a call is rejected because the circuit is open."""

    def __init__(self, retry_after: float):
        self.retry_after = max(0.0, retry_after)
        super().__init__(f"Circuit open; retry after {self.retry_after:.3f}s")


class CircuitBreaker:
    def __init__(
        self,
        failure_threshold: int = 3,
        reset_timeout: float = 30.0,
        *,
        window_size: int = 20,
        min_calls: Optional[int] = None,
        failure_rate: float = 0.5,
        success_threshold: int = 2,
        half_open_max_probes: int = 1,
        clock: Callable[[], float] = time.monotonic,
    ):
        if failure_threshold < 1 or window_size < 1 or success_threshold < 1:
            raise ValueError("thresholds and window_size must be >= 1")
        if not 0 < failure_rate <= 1:
            raise ValueError("failure_rate must be in (0, 1]")
        if reset_timeout < 0 or half_open_max_probes < 1:
            raise ValueError("reset_timeout >= 0 and half_open_max_probes >= 1")
        self.threshold = failure_threshold
        self.timeout = reset_timeout
        self.window_size = window_size
        # Default: judge the rate only after enough samples to mean something.
        self.min_calls = min_calls if min_calls is not None else min(window_size, max(failure_threshold, 5))
        self.failure_rate = failure_rate
        self.success_threshold = success_threshold
        self.half_open_max_probes = half_open_max_probes
        self._clock = clock
        self._lock = threading.Lock()
        self._window: deque[bool] = deque(maxlen=window_size)  # True = success
        self.state = CLOSED
        self.failures = 0  # consecutive failures, kept for simple callers
        self.opened_at = 0.0
        self._probe_in_flight = 0
        self._probe_successes = 0
        self._stats = {"calls": 0, "successes": 0, "failures": 0,
                       "rejected": 0, "fallbacks": 0, "trips": 0}

    # -- internals ---------------------------------------------------------
    def _trip(self) -> None:
        self.state = OPEN
        self.opened_at = self._clock()
        self._probe_in_flight = 0
        self._probe_successes = 0
        self._stats["trips"] += 1

    def _admit(self) -> str:
        """Return the state this call runs under, or raise CircuitOpenError."""
        with self._lock:
            self._stats["calls"] += 1
            if self.state == OPEN:
                elapsed = self._clock() - self.opened_at
                if elapsed >= self.timeout:
                    self.state = HALF_OPEN
                    self._probe_successes = 0
                else:
                    self._stats["rejected"] += 1
                    raise CircuitOpenError(self.timeout - elapsed)
            if self.state == HALF_OPEN:
                if self._probe_in_flight >= self.half_open_max_probes:
                    self._stats["rejected"] += 1
                    raise CircuitOpenError(0.0)
                self._probe_in_flight += 1
            return self.state

    def _record(self, ran_as: str, ok: bool) -> None:
        with self._lock:
            self._stats["successes" if ok else "failures"] += 1
            if ran_as == HALF_OPEN:
                self._probe_in_flight = max(0, self._probe_in_flight - 1)
                if not ok:
                    self.failures += 1
                    self._trip()
                    return
                self._probe_successes += 1
                if self._probe_successes >= self.success_threshold:
                    self.state = CLOSED
                    self.failures = 0
                    self._window.clear()
                return
            self._window.append(ok)
            self.failures = 0 if ok else self.failures + 1
            if self.failures >= self.threshold:
                self._trip()
            elif len(self._window) >= self.min_calls:
                rate = 1.0 - (sum(self._window) / len(self._window))
                if rate >= self.failure_rate:
                    self._trip()

    # -- public API --------------------------------------------------------
    def call(self, fn: Callable[[], T], fallback: Optional[Callable[[], T]] = None) -> T:
        """Run ``fn`` under breaker protection.

        When the circuit is open and ``fallback`` is given, the fallback
        result is returned instead of raising :class:`CircuitOpenError`.
        Downstream exceptions always propagate unchanged.
        """
        try:
            ran_as = self._admit()
        except CircuitOpenError:
            if fallback is None:
                raise
            with self._lock:
                self._stats["fallbacks"] += 1
            return fallback()
        try:
            result = fn()
        except Exception:
            self._record(ran_as, ok=False)
            raise
        self._record(ran_as, ok=True)
        return result

    def stats(self) -> dict[str, Any]:
        with self._lock:
            window = list(self._window)
            return {
                **self._stats,
                "state": self.state,
                "window_calls": len(window),
                "window_failure_rate": (1.0 - sum(window) / len(window)) if window else 0.0,
                "consecutive_failures": self.failures,
            }

    def reset(self) -> None:
        with self._lock:
            self.state = CLOSED
            self.failures = 0
            self._window.clear()
            self._probe_in_flight = 0
            self._probe_successes = 0


def _demo() -> None:
    now = [0.0]
    breaker = CircuitBreaker(2, 10, clock=lambda: now[0])

    def failing() -> None:
        raise ValueError("downstream down")

    for _ in range(2):
        try:
            breaker.call(failing)
        except ValueError:
            pass
    print("after 2 failures:", breaker.state)
    print("fallback while open:", breaker.call(lambda: "live", fallback=lambda: "cached"))
    now[0] += 11  # past reset_timeout -> half-open probes
    print("probe 1:", breaker.call(lambda: "ok"), breaker.state)
    print("probe 2:", breaker.call(lambda: "ok"), breaker.state)
    print("stats:", breaker.stats())


if __name__ == "__main__":
    _demo()
