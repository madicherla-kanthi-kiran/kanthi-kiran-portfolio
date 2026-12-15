# Agent DAG Runner

Async dependency graph orchestrator in pure Python (`graphlib.TopologicalSorter` + `asyncio`) with cycle detection, bounded fan-out concurrency, exponential backoff retries, per-task timeouts, and downstream failure skipping.

## Key API (`dag_runner.py`)

- `TaskNode(name, fn, deps=(), retries=0, backoff_base=0.05, timeout=None)` — immutable task definition supporting both async coroutines and sync callables (with optional dependency results mapping argument).
- `DAGRunner(nodes, max_concurrency=4)` — validates dependencies and acyclicity upfront (raising `CycleError` on cycles, `ValueError` on duplicate/unknown nodes).
  - `await runner.run()` — executes ready waves concurrently using `asyncio.Semaphore` and `asyncio.wait(..., FIRST_COMPLETED)`, returning `{status, results, failed_tasks, trace, total_duration_ms}`.
  - `runner.run_sync()` — runs `asyncio.run(self.run())` on standard OS environments and automatically falls back to `_LocalTimerLoop` when loopback `socket.socketpair()` is blocked in restricted sandboxes.

## Quick Run

```bash
python dag_runner.py --max-concurrency 2
```
