# Circuit Breaker

A thread-safe circuit breaker in pure Python (standard library only) that
protects a caller from a failing downstream service: instead of piling
requests onto something already down, calls fail fast, optionally serving a
fallback, and recovery is probed gradually instead of all at once.

## How it works

| State | Behaviour |
|---|---|
| `CLOSED` | Calls pass through. Outcomes fill a bounded sliding window. The breaker trips on `failure_threshold` consecutive failures **or** when the window failure rate reaches `failure_rate` after at least `min_calls` samples — so alternating fail/success traffic still trips it. |
| `OPEN` | Calls are rejected immediately with `CircuitOpenError` (carrying `retry_after` seconds) or served by the `fallback`, without touching the downstream. |
| `HALF_OPEN` | After `reset_timeout`, at most `half_open_max_probes` concurrent probe calls are admitted. `success_threshold` consecutive probe successes close the breaker and clear the window; any probe failure re-opens it and restarts the timeout. |

Design choices worth noting:

- **Injectable clock** — every transition is deterministically testable
  without sleeping; production defaults to `time.monotonic`.
- **Bounded memory** — the outcome window is a fixed-size deque.
- **Downstream exceptions propagate unchanged**; only open-circuit
  rejection is converted, and only when a fallback is supplied.
- **`stats()`** exposes calls, successes, failures, rejections, fallbacks,
  trips, state and the current window failure rate for monitoring.

## Run

```bash
python breaker.py
```

```text
after 2 failures: OPEN
fallback while open: cached
probe 1: ok HALF_OPEN
probe 2: ok CLOSED
```

## Verified

- 9 unit tests (`tests/test_circuit_breaker.py`): consecutive-failure trip,
  fail-fast without touching downstream, fallback, half-open recovery,
  failed-probe re-open with restarted timeout, failure-rate trip without a
  consecutive run, success resetting the streak, probe limit under
  concurrency, stats/reset, and invalid-config rejection.
- Full repo suite: 27 tests pass.
- Benchmark (this machine): 20,000 open-circuit rejections in 0.058s —
  about 346,000/sec, ~2.9 µs per rejected call, versus waiting on a dead
  downstream's timeout for every request.
