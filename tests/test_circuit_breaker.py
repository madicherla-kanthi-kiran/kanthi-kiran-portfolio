"""Tests for the circuit breaker. Runs under pytest and unittest."""
import os
import sys
import threading
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "projects", "circuit-breaker"))

from breaker import CLOSED, HALF_OPEN, OPEN, CircuitBreaker, CircuitOpenError


def boom():
    raise ValueError("downstream down")


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


class TestCircuitBreaker(unittest.TestCase):
    def test_consecutive_failures_trip_and_fail_fast(self):
        clock = FakeClock()
        b = CircuitBreaker(2, 10, clock=clock)
        for _ in range(2):
            with self.assertRaises(ValueError):
                b.call(boom)
        self.assertEqual(b.state, OPEN)
        calls = []
        with self.assertRaises(CircuitOpenError) as ctx:
            b.call(lambda: calls.append(1))
        self.assertEqual(calls, [])  # downstream never touched while open
        self.assertAlmostEqual(ctx.exception.retry_after, 10.0)

    def test_fallback_returned_while_open(self):
        b = CircuitBreaker(1, 10, clock=FakeClock())
        with self.assertRaises(ValueError):
            b.call(boom)
        self.assertEqual(b.call(lambda: "live", fallback=lambda: "cached"), "cached")
        self.assertEqual(b.stats()["fallbacks"], 1)

    def test_half_open_probes_close_after_success_threshold(self):
        clock = FakeClock()
        b = CircuitBreaker(1, 10, success_threshold=2, clock=clock)
        with self.assertRaises(ValueError):
            b.call(boom)
        clock.now += 11
        self.assertEqual(b.call(lambda: "ok"), "ok")
        self.assertEqual(b.state, HALF_OPEN)  # one probe is not proof yet
        self.assertEqual(b.call(lambda: "ok"), "ok")
        self.assertEqual(b.state, CLOSED)

    def test_failed_probe_reopens_and_restarts_timeout(self):
        clock = FakeClock()
        b = CircuitBreaker(1, 10, clock=clock)
        with self.assertRaises(ValueError):
            b.call(boom)
        clock.now += 11
        with self.assertRaises(ValueError):
            b.call(boom)  # probe fails
        self.assertEqual(b.state, OPEN)
        clock.now += 5  # only half the new timeout
        with self.assertRaises(CircuitOpenError):
            b.call(lambda: "ok")

    def test_failure_rate_trips_without_consecutive_run(self):
        # Alternating fail/success never hits 3 consecutive failures,
        # but a 50% failure rate over the window still trips it.
        b = CircuitBreaker(3, 10, window_size=10, min_calls=6,
                           failure_rate=0.5, clock=FakeClock())
        for _ in range(3):
            with self.assertRaises(ValueError):
                b.call(boom)
            if b.state != OPEN:
                b.call(lambda: "ok")
        self.assertEqual(b.state, OPEN)

    def test_success_resets_consecutive_failures(self):
        b = CircuitBreaker(3, 10, min_calls=100, clock=FakeClock())
        for _ in range(2):
            with self.assertRaises(ValueError):
                b.call(boom)
        b.call(lambda: "ok")
        for _ in range(2):
            with self.assertRaises(ValueError):
                b.call(boom)
        self.assertEqual(b.state, CLOSED)

    def test_half_open_probe_limit_under_concurrency(self):
        clock = FakeClock()
        b = CircuitBreaker(1, 10, half_open_max_probes=1, clock=clock)
        with self.assertRaises(ValueError):
            b.call(boom)
        clock.now += 11
        started, release = threading.Event(), threading.Event()

        def slow_probe():
            started.set()
            release.wait(2)
            return "ok"

        probe = threading.Thread(target=lambda: b.call(slow_probe))
        probe.start()
        self.assertTrue(started.wait(2))
        with self.assertRaises(CircuitOpenError):
            b.call(lambda: "second probe must be rejected")
        release.set()
        probe.join(2)

    def test_stats_and_reset(self):
        b = CircuitBreaker(2, 10, clock=FakeClock())
        b.call(lambda: 1)
        with self.assertRaises(ValueError):
            b.call(boom)
        stats = b.stats()
        self.assertEqual((stats["successes"], stats["failures"]), (1, 1))
        self.assertAlmostEqual(stats["window_failure_rate"], 0.5)
        b.reset()
        self.assertEqual(b.state, CLOSED)
        self.assertEqual(b.stats()["window_calls"], 0)

    def test_invalid_config_rejected(self):
        with self.assertRaises(ValueError):
            CircuitBreaker(0)
        with self.assertRaises(ValueError):
            CircuitBreaker(1, failure_rate=0)


if __name__ == "__main__":
    unittest.main()
