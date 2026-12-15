# Failure Modes & Graceful Degradation

> Catalog of expected failure conditions, defensive bounds, and verified recovery behavior across the portfolio modules and static 8-lab workbench.

---

## 1. DAG Orchestration & Windows Sandbox Failures (`projects/agent-dag-runner/dag_runner.py`)

| Failure Mode | Trigger | Fail-Safe Behavior | Verification |
|---|---|---|---|
| **Cyclic Task Graph** | Task A depends on B and B depends on A | `DAGRunner.__init__` calls `graphlib.TopologicalSorter.prepare()` pre-flight and raises `CycleError` before any task runs. | [`tests/test_dag_runner.py`](../tests/test_dag_runner.py) (`test_cycle_detection_raises_cycle_error`) |
| **Unknown Dependency** | `TaskNode.deps` references missing task name | Constructor rejects immediately with `ValueError`. | `test_unknown_dependency_raises_value_error` |
| **Transient Task Exception** | Flaky async/sync step fails before completion | Retries up to `node.retries` with exponential backoff `backoff_base * (2 ** (attempts - 1))`. | `test_retries_with_exponential_backoff_succeeds` |
| **Task Timeout & Cascade** | Step exceeds `node.timeout` | `asyncio.wait_for` cancels step, records `"Timeout after ...s"` (`status: "failed"`), and marks all downstream dependents `"skipped"`. | `test_timeout_and_downstream_skip_on_failure` |
| **Windows Loopback Socket Block** | Restricted sandbox denies `AF_INET` socketpair (`WinError 10013` / `EACCES`) | `_socketpair_works()` probes `127.0.0.1:0` (`0.05s` timeout); on `OSError`, `run_sync()` falls back cleanly to `_LocalTimerLoop`. | [ADR-003](adr/003-windows-sandbox-and-resilience-boundaries.md) |

---

## 2. Downstream Outages & Traffic Bursts (`circuit-breaker/breaker.py`, `rate-limiter/limiter.py`)

| Failure Mode | Trigger | Fail-Safe Behavior | Verification |
|---|---|---|---|
| **Downstream Service Degradation** | Consecutive failures or sliding-window failure rate breaches threshold | `CircuitBreaker` trips `CLOSED -> OPEN`, immediately rejecting calls or returning fallback without hammering downstream. | [`tests/test_circuit_breaker.py`](../tests/test_circuit_breaker.py) (`9` tests) |
| **Failed Recovery Probe** | Probe call fails while `HALF_OPEN` | Immediately transitions back to `OPEN` and resets the cooldown timer; concurrency in `HALF_OPEN` is capped by `half_open_max_calls`. | `test_failed_probe_reopens_and_restarts_timeout` |
| **Traffic Burst / Tenant Exhaustion** | Client exceeds bucket capacity or creates many idle tenant keys | `TokenBucket`, `SlidingWindowLog`, and `LeakyBucket` reject excess requests in `O(1)`/bounded time; `TenantLimiterStore` evicts expired tenants via TTL. | [`tests/test_rate_limiter.py`](../tests/test_rate_limiter.py) (`6` tests) |

---

## 3. HTTP API & Webhook Ingestion (`notes-api/app.py`, `webhook-gateway/gateway.py`)

| Failure Mode | Trigger | Fail-Safe Behavior | Verification |
|---|---|---|---|
| **Malformed / Oversized HTTP POST** | Invalid JSON, negative `Content-Length`, or body `> 1_048_576` bytes | `NotesHandler.do_POST` returns HTTP `400` with structured JSON `{"error": ...}` and never crashes the server thread. | [`tests/test_secondary_projects.py`](../tests/test_secondary_projects.py) |
| **Invalid Route / Missing Resource** | Non-numeric `/notes/<id>` or unknown ID | Returns `400` for invalid ID format and `404` for missing notes; `NotesStore` guards mutations with `threading.Lock`. | `test_notes_api_real_http_lifecycle` |
| **Stale / Tampered / Replayed Webhook** | Timestamp outside `300s` window, invalid HMAC, or reused `delivery_id` | `verify_delivery()` fails closed with `(False, "stale_timestamp" \| "bad_signature" \| "replay")` without echoing secrets. | [`tests/test_advanced_systems.py`](../tests/test_advanced_systems.py) |

---

## 4. MLOps Drift, Telemetry & Numerical Guardrails (`mlops-drift/drift.py`, `telemetry-anomaly/anomaly.py`)

| Failure Mode | Trigger | Fail-Safe Behavior | Verification |
|---|---|---|---|
| **Distribution / Calibration Shift** | Feature drift (`PSI / KS > 0.2`) or calibration degradation (`ECE`) | `mlops-drift/drift.py` surfaces warning/rollback policy decisions before silent accuracy collapse reaches production. | [`tests/test_advanced_systems.py`](../tests/test_advanced_systems.py) |
| **Unbounded Telemetry Stream** | High-frequency metric stream exceeding memory budget | `RingBuffer` enforces fixed-capacity circular storage (`O(1)` memory) and computes `p50`/`p95`/`p99`; EWMA detector guards warmup steps before flagging anomalies. | `test_telemetry_anomaly_detector_ring_buffer_and_percentiles` |
| **QUBO Exponential Blowup** | Passing oversized graphs to $2^n$ brute-force solver | `qubo-qaoa-lab/optimizer.py` enforces explicit solver size guards and delegates larger instances to Simulated Annealing. | [`tests/test_qubo_qaoa.py`](../tests/test_qubo_qaoa.py) (`test_solver_size_guards`) |

---

## 5. Missing Optional Dependencies, Empty Inputs & Static Assets

- **Optional Python Packages Missing (`cv2`, `pandas`, `openpyxl`):** `projects/defect-detector/detect.py` uses pure-Python Sobel, Otsu, and iterative BFS; `projects/excel-cleaner/clean.py` falls back to stdlib `csv` when `pd` is unavailable (verified via `monkeypatch.setattr(clean_mod, "pd", None)` in `tests/test_secondary_projects.py`).
- **Empty Corpus / Empty Query / Malformed CLI Input:** `mini-rag-search/rag.py` and `demo.html#rag` surface clean empty-corpus/no-match states instead of raising division-by-zero errors; `expense-tracker`, `job-tracker`, and `study-planner` raise explicit `ValueError` on invalid amounts, stages, or `days <= 0`.
- **Missing Portrait or Certificate Images:** `attachImageFallback()` in `assets/js/main.js` catches image load errors and swaps in deterministic `data:image/svg+xml` badges (`buildPortraitFallbackSvg()`, `buildCertificateFallbackSvg()`), permitted under `img-src 'self' data:`.
- **Broken Resume PDF or Static Config Drift:** `scripts/build_resume.py --check` validates `resume.pdf` (1 page, 12 clickable links, 4,348 extracted characters), and `.github/workflows/ci.yml` validates JSON (`manifest.json`, `vercel.json`), TOML (`pyproject.toml`), and XML (`sitemap.xml`) on every push and PR.
