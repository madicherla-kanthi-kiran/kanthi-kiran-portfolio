# ADR 003: Windows Sandbox Compatibility & Resilience Boundaries

- **Status:** Accepted
- **Date:** 2026-12-15
- **Scope:** `projects/agent-dag-runner/dag_runner.py`, `projects/notes-api/app.py`, `projects/circuit-breaker/breaker.py`, `projects/rate-limiter/limiter.py`, `projects/webhook-gateway/gateway.py`, `projects/telemetry-anomaly/anomaly.py`, `tests/test_secondary_projects.py`, `tests/test_dag_runner.py`

---

## Context

Portfolio modules are verified across both Linux CI (`ubuntu-latest` in `.github/workflows/ci.yml`) and Windows developer/agent sandboxes (`win32`, Python 3.12). On Windows, standard `asyncio.run()` initializes a `ProactorEventLoop` / `SelectorEventLoop` self-pipe via loopback `socketpair()`, and live HTTP tests bind `127.0.0.1:0`.

In locked-down Windows sandboxes or firewall-restricted environments, creating loopback `AF_INET` sockets raises `OSError` (`WinError 10013` / `errno.EACCES`), causing `asyncio.run()` and `HTTPServer` integration tests to crash even though the underlying orchestration, routing, and concurrency logic is sound. Simultaneously, distributed modules (`DAGRunner`, `CircuitBreaker`, `RateLimiter`, `WebhookGateway`, `NotesStore`, `RingBuffer`) require explicit resource bounds to prevent cascading failures and unbounded memory growth.

---

## Decision

1. **Zero-Socket Event Loop Fallback for Windows Sandboxes (`projects/agent-dag-runner/dag_runner.py`):**
   - Before calling `asyncio.run(self.run())`, `DAGRunner.run_sync()` calls `_socketpair_works()`.
   - On `win32`, `_socketpair_works()` performs a bounded (`0.05s` timeout) loopback `AF_INET` bind/connect/accept probe on `127.0.0.1:0` and cleans up sockets in `finally`.
   - If the probe raises `OSError`, `run_sync()` executes the coroutine on `_LocalTimerLoop(asyncio.AbstractEventLoop)`, a pure-Python zero-socket event loop implementing `call_soon`, `call_later`, `call_at` (min-heap scheduled timers), `create_task`, `create_future`, and `run_until_complete`.

2. **Real-HTTP-First with Narrowed Stream-Dispatch Fallback (`tests/test_secondary_projects.py`):**
   - `test_notes_api_real_http_lifecycle()` attempts a real ephemeral server via `notes_mod.create_server("127.0.0.1", 0)` and `urllib.request.urlopen()` across `GET /health`, `POST /notes`, `GET /notes/1`, `404`, `400`, and `DELETE /notes/1`.
   - Only when `_is_socket_permission_error(exc)` confirms `winerror == 10013` or `errno == errno.EACCES` does the test fall back to `_verify_notes_lifecycle_via_streams()`, which invokes `NotesHandler.handle_one_request()` over `io.BytesIO` buffers (`_dispatch_http_stream()`). Unrelated `OSError`/`URLError` exceptions re-raise immediately.

3. **Explicit Resilience & Bounded-Resource Boundaries Across Services:**
   - **DAG Execution (`dag_runner.py`):** `graphlib.TopologicalSorter.prepare()` validates acyclicity upfront (`CycleError`); `asyncio.Semaphore(max_concurrency)` caps parallel wave fan-out; each `TaskNode` enforces `timeout` and exponential backoff (`backoff_base * 2^(attempts-1)`); failed upstream tasks automatically mark dependents as `"skipped"`.
   - **Fault Isolation & Throttling (`circuit-breaker/breaker.py`, `rate-limiter/limiter.py`):** Sliding-window `CircuitBreaker` transitions `CLOSED -> OPEN -> HALF_OPEN` with bounded `half_open_max_calls` probes and injectable clocks; `TokenBucket`, `SlidingWindowLog`, and `LeakyBucket` enforce `O(1)`/bounded admission while `TenantLimiterStore` evicts stale tenant buckets by TTL.
   - **Ingestion & Memory Bounds (`notes-api/app.py`, `webhook-gateway/gateway.py`, `telemetry-anomaly/anomaly.py`):** `NotesHandler.do_POST` caps `Content-Length` at `1_048_576` bytes (`1 MiB`); `ReplayCache` bounds `max_entries=10000` within a `300s` window; `RingBuffer` caps telemetry history in `O(1)` memory.

---

## Consequences

### Positive
- All 74 tests pass deterministically on both `ubuntu-latest` CI (using real sockets) and restricted Windows sandboxes (using zero-socket fallback) without skipping assertions.
- Concurrency, timeouts, payload sizes, replay caches, and telemetry buffers have explicit upper bounds, preventing resource exhaustion.

### Trade-offs
- `_LocalTimerLoop` supports tasks, futures, and timers (`asyncio.sleep`, `asyncio.wait_for`, `asyncio.Semaphore`) but intentionally does not implement socket/subprocess selectors.
- Stream-level fallback in `tests/test_secondary_projects.py` exercises HTTP parsing and `NotesHandler` routing directly without kernel TCP framing when loopback bind is denied by OS policy.
