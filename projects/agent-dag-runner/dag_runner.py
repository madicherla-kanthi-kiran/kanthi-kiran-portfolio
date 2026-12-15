"""Async DAG task orchestrator with topological sorting, fan-out/fan-in, retries, and timeouts."""

from __future__ import annotations

import argparse
import asyncio
import graphlib
import heapq
import inspect
import itertools
import json
import socket
import sys
import time
from collections import deque
from dataclasses import dataclass, field
from typing import Any, Callable, Sequence


class CycleError(ValueError):
    """Raised when the task dependency graph contains a cycle."""


@dataclass(frozen=True)
class TaskNode:
    """Single executable node within a task dependency DAG."""

    name: str
    fn: Callable[..., Any]
    deps: tuple[str, ...] = field(default_factory=tuple)
    retries: int = 0
    backoff_base: float = 0.05
    timeout: float | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("TaskNode.name must be a non-empty string")
        if not callable(self.fn):
            raise TypeError("TaskNode.fn must be callable")
        if isinstance(self.deps, list):
            object.__setattr__(self, "deps", tuple(self.deps))
        if self.retries < 0:
            raise ValueError("retries must be >= 0")
        if self.backoff_base < 0:
            raise ValueError("backoff_base must be >= 0")
        if self.timeout is not None and self.timeout <= 0:
            raise ValueError("timeout must be > 0 when specified")


def _accepts_dep_context(fn: Callable[..., Any]) -> bool:
    try:
        sig = inspect.signature(fn)
    except (ValueError, TypeError):
        return False
    for param in sig.parameters.values():
        if param.kind in (
            inspect.Parameter.POSITIONAL_ONLY,
            inspect.Parameter.POSITIONAL_OR_KEYWORD,
            inspect.Parameter.VAR_POSITIONAL,
        ):
            return True
    return False


class DAGRunner:
    """Execute a validated TaskNode DAG concurrently with bounded fan-out and retry backoff."""

    def __init__(self, nodes: Sequence[TaskNode], max_concurrency: int = 4) -> None:
        if isinstance(max_concurrency, bool) or not isinstance(max_concurrency, int) or max_concurrency < 1:
            raise ValueError("max_concurrency must be an integer >= 1")

        node_map: dict[str, TaskNode] = {}
        for node in nodes:
            if node.name in node_map:
                raise ValueError(f"Duplicate TaskNode name: {node.name}")
            node_map[node.name] = node

        for node in node_map.values():
            for dep in node.deps:
                if dep not in node_map:
                    raise ValueError(f"Task '{node.name}' depends on unknown task '{dep}'")

        # Validate acyclicity upfront
        sorter = self._build_sorter(node_map)
        try:
            sorter.prepare()
        except graphlib.CycleError as exc:
            raise CycleError(f"Cycle detected in task DAG: {exc}") from exc

        self.nodes = node_map
        self.max_concurrency = max_concurrency

    @staticmethod
    def _build_sorter(node_map: dict[str, TaskNode]) -> graphlib.TopologicalSorter:
        graph = {name: set(node.deps) for name, node in node_map.items()}
        return graphlib.TopologicalSorter(graph)

    async def _execute_node(
        self,
        node: TaskNode,
        dep_results: dict[str, Any],
        sem: asyncio.Semaphore,
        t0: float,
    ) -> tuple[str, bool, Any, dict[str, Any]]:
        takes_arg = _accepts_dep_context(node.fn)
        attempts = 0
        last_error = ""
        started_at = round((time.monotonic() - t0) * 1000.0, 3)

        async with sem:
            while attempts <= node.retries:
                attempts += 1
                try:
                    if asyncio.iscoroutinefunction(node.fn):
                        coro = node.fn(dep_results) if takes_arg else node.fn()
                        result = (
                            await asyncio.wait_for(coro, timeout=node.timeout)
                            if node.timeout is not None
                            else await coro
                        )
                    else:
                        attempt_start = time.monotonic()
                        raw = node.fn(dep_results) if takes_arg else node.fn()
                        if inspect.isawaitable(raw):
                            result = (
                                await asyncio.wait_for(raw, timeout=node.timeout)
                                if node.timeout is not None
                                else await raw
                            )
                        else:
                            result = raw
                            if node.timeout is not None and (time.monotonic() - attempt_start) > node.timeout:
                                raise asyncio.TimeoutError(f"Task '{node.name}' exceeded timeout {node.timeout}s")

                    finished_at = round((time.monotonic() - t0) * 1000.0, 3)
                    return (
                        node.name,
                        True,
                        result,
                        {
                            "status": "ok",
                            "attempts": attempts,
                            "deps": list(node.deps),
                            "started_at_ms": started_at,
                            "finished_at_ms": finished_at,
                            "duration_ms": round(finished_at - started_at, 3),
                        },
                    )
                except asyncio.TimeoutError:
                    last_error = f"Timeout after {node.timeout}s"
                except Exception as exc:  # noqa: BLE001
                    last_error = f"{type(exc).__name__}: {exc}"

                if attempts <= node.retries:
                    await asyncio.sleep(node.backoff_base * (2 ** (attempts - 1)))

        finished_at = round((time.monotonic() - t0) * 1000.0, 3)
        return (
            node.name,
            False,
            None,
            {
                "status": "failed",
                "attempts": attempts,
                "deps": list(node.deps),
                "started_at_ms": started_at,
                "finished_at_ms": finished_at,
                "duration_ms": round(finished_at - started_at, 3),
                "error": last_error,
            },
        )

    async def run(self) -> dict[str, Any]:
        """Execute the DAG asynchronously and return a JSON-serializable execution trace."""
        sorter = self._build_sorter(self.nodes)
        sorter.prepare()
        sem = asyncio.Semaphore(self.max_concurrency)
        t0 = time.monotonic()

        results: dict[str, Any] = {}
        failed: set[str] = set()
        trace: dict[str, dict[str, Any]] = {}
        in_flight: set[asyncio.Task] = set()

        def _schedule_ready() -> None:
            for name in sorter.get_ready():
                node = self.nodes[name]
                failed_deps = [d for d in node.deps if d in failed]
                if failed_deps:
                    failed.add(name)
                    trace[name] = {
                        "status": "skipped",
                        "attempts": 0,
                        "deps": list(node.deps),
                        "started_at_ms": round((time.monotonic() - t0) * 1000.0, 3),
                        "finished_at_ms": round((time.monotonic() - t0) * 1000.0, 3),
                        "duration_ms": 0.0,
                        "error": f"Skipped due to failed dependencies: {', '.join(failed_deps)}",
                    }
                    sorter.done(name)
                else:
                    dep_ctx = {d: results[d] for d in node.deps}
                    task = asyncio.create_task(self._execute_node(node, dep_ctx, sem, t0))
                    in_flight.add(task)

        while sorter.is_active():
            _schedule_ready()
            if not in_flight:
                continue
            done_tasks, in_flight = await asyncio.wait(in_flight, return_when=asyncio.FIRST_COMPLETED)
            for finished in done_tasks:
                name, ok, value, node_trace = await finished
                trace[name] = node_trace
                if ok:
                    results[name] = value
                else:
                    failed.add(name)
                sorter.done(name)

        total_duration_ms = round((time.monotonic() - t0) * 1000.0, 3)
        return {
            "status": "ok" if not failed else "failed",
            "results": results,
            "failed_tasks": sorted(failed),
            "trace": trace,
            "total_duration_ms": total_duration_ms,
        }

    def run_sync(self) -> dict[str, Any]:
        """Execute the DAG synchronously via asyncio.run() or zero-socket fallback."""
        if _socketpair_works():
            return asyncio.run(self.run())
        loop = _LocalTimerLoop()
        try:
            return loop.run_until_complete(self.run())
        finally:
            loop.close()


def _socketpair_works() -> bool:
    """Probe non-blockingly whether loopback socketpair works on Windows."""
    if sys.platform != "win32":
        return True
    lsock = None
    csock = None
    ssock = None
    try:
        lsock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        lsock.settimeout(0.05)
        lsock.bind(("127.0.0.1", 0))
        lsock.listen(1)
        addr = lsock.getsockname()
        csock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        csock.settimeout(0.05)
        csock.connect(addr)
        ssock, _ = lsock.accept()
        return True
    except OSError:
        return False
    finally:
        for sock in (ssock, csock, lsock):
            if sock is not None:
                try:
                    sock.close()
                except OSError:
                    pass


class _LocalTimerLoop(asyncio.AbstractEventLoop):
    """Pure-Python zero-socket event loop supporting tasks, futures, and timers."""

    def __init__(self) -> None:
        self._ready: deque[asyncio.Handle] = deque()
        self._scheduled: list[tuple[float, int, asyncio.TimerHandle]] = []
        self._seq = itertools.count()
        self._running = False
        self._stopping = False
        self._closed = False
        self._debug = False
        self._task_factory: Any = None
        self._exception_handler: Any = None

    def get_debug(self) -> bool:
        return self._debug

    def set_debug(self, enabled: bool) -> None:
        self._debug = bool(enabled)

    def is_running(self) -> bool:
        return self._running

    def is_closed(self) -> bool:
        return self._closed

    def time(self) -> float:
        return time.monotonic()

    def stop(self) -> None:
        self._stopping = True

    def close(self) -> None:
        self._ready.clear()
        self._scheduled.clear()
        self._closed = True

    def call_soon(self, callback: Callable[..., Any], *args: Any, context: Any = None) -> asyncio.Handle:
        if self._closed:
            raise RuntimeError("Event loop is closed")
        handle = asyncio.Handle(callback, args, self, context)
        self._ready.append(handle)
        return handle

    def call_soon_threadsafe(self, callback: Callable[..., Any], *args: Any, context: Any = None) -> asyncio.Handle:
        return self.call_soon(callback, *args, context=context)

    def call_later(
        self, delay: float, callback: Callable[..., Any], *args: Any, context: Any = None
    ) -> asyncio.TimerHandle:
        return self.call_at(self.time() + delay, callback, *args, context=context)

    def call_at(
        self, when: float, callback: Callable[..., Any], *args: Any, context: Any = None
    ) -> asyncio.TimerHandle:
        if self._closed:
            raise RuntimeError("Event loop is closed")
        timer = asyncio.TimerHandle(when, callback, args, self, context)
        heapq.heappush(self._scheduled, (when, next(self._seq), timer))
        timer._scheduled = True
        return timer

    def _timer_handle_cancelled(self, handle: asyncio.TimerHandle) -> None:
        pass

    def create_future(self) -> asyncio.Future[Any]:
        return asyncio.Future(loop=self)

    def create_task(self, coro: Any, *, name: str | None = None, context: Any = None) -> asyncio.Task[Any]:
        if self._closed:
            raise RuntimeError("Event loop is closed")
        if self._task_factory is not None:
            return self._task_factory(self, coro)
        return asyncio.Task(coro, loop=self, name=name, context=context)

    def set_task_factory(self, factory: Any) -> None:
        self._task_factory = factory

    def get_task_factory(self) -> Any:
        return self._task_factory

    def set_exception_handler(self, handler: Any) -> None:
        self._exception_handler = handler

    def get_exception_handler(self) -> Any:
        return self._exception_handler

    def default_exception_handler(self, context: dict[str, Any]) -> None:
        pass

    def call_exception_handler(self, context: dict[str, Any]) -> None:
        if self._exception_handler is not None:
            self._exception_handler(self, context)
        else:
            self.default_exception_handler(context)

    def _drain_due_timers(self) -> None:
        now = self.time()
        while self._scheduled:
            when, _, timer = self._scheduled[0]
            if timer.cancelled():
                heapq.heappop(self._scheduled)
                continue
            if when <= now:
                heapq.heappop(self._scheduled)
                timer._scheduled = False
                self._ready.append(timer)
            else:
                break

    def run_until_complete(self, future: Any) -> Any:
        if self._closed:
            raise RuntimeError("Event loop is closed")
        if self._running:
            raise RuntimeError("This event loop is already running")
        task = asyncio.ensure_future(future, loop=self)
        task.add_done_callback(lambda _fut: self.stop())
        self._running = True
        self._stopping = False
        prev_running = asyncio.events._get_running_loop()
        asyncio.events._set_running_loop(self)
        try:
            while not self._stopping:
                self._drain_due_timers()
                if not self._ready:
                    if not self._scheduled:
                        break
                    delay = max(0.0, self._scheduled[0][0] - self.time())
                    if delay > 0.0:
                        time.sleep(delay)
                    continue
                ntodo = len(self._ready)
                for _ in range(ntodo):
                    handle = self._ready.popleft()
                    if not handle.cancelled():
                        handle._run()
        finally:
            self._running = False
            asyncio.events._set_running_loop(prev_running)
        if not task.done():
            raise RuntimeError("Event loop stopped before Future completed")
        return task.result()


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Agent DAG Runner demo")
    parser.add_argument("--max-concurrency", type=int, default=2)
    args = parser.parse_args(argv)

    async def fetch_docs():
        await asyncio.sleep(0.01)
        return ["doc_a", "doc_b"]

    async def embed_a(deps):
        await asyncio.sleep(0.01)
        return f"emb:{deps['fetch'][0]}"

    async def embed_b(deps):
        await asyncio.sleep(0.01)
        return f"emb:{deps['fetch'][1]}"

    def merge(deps):
        return [deps["embed_a"], deps["embed_b"]]

    runner = DAGRunner(
        [
            TaskNode("fetch", fetch_docs),
            TaskNode("embed_a", embed_a, deps=("fetch",)),
            TaskNode("embed_b", embed_b, deps=("fetch",)),
            TaskNode("merge", merge, deps=("embed_a", "embed_b")),
        ],
        max_concurrency=args.max_concurrency,
    )
    print(json.dumps(runner.run_sync(), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
