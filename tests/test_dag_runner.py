"""Comprehensive tests for projects/agent-dag-runner/dag_runner.py."""

from __future__ import annotations

import asyncio
import importlib.util
import json
import os
import sys
import pytest

_DAG_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "projects", "agent-dag-runner", "dag_runner.py")
)
_SPEC = importlib.util.spec_from_file_location("agent_dag_runner_dag_runner", _DAG_PATH)
dag_runner = importlib.util.module_from_spec(_SPEC)
assert _SPEC and _SPEC.loader
sys.modules[_SPEC.name] = dag_runner
_SPEC.loader.exec_module(dag_runner)


def test_cycle_detection_raises_cycle_error():
    nodes = [
        dag_runner.TaskNode("a", lambda: 1, deps=("b",)),
        dag_runner.TaskNode("b", lambda: 2, deps=("a",)),
    ]
    with pytest.raises(dag_runner.CycleError):
        dag_runner.DAGRunner(nodes)


def test_unknown_dependency_raises_value_error():
    nodes = [dag_runner.TaskNode("a", lambda: 1, deps=("missing",))]
    with pytest.raises(ValueError):
        dag_runner.DAGRunner(nodes)


def test_fan_out_fan_in_concurrency_bound():
    active = 0
    peak = 0

    async def root():
        return 10

    def make_branch(delta: int):
        async def _worker(deps):
            nonlocal active, peak
            active += 1
            peak = max(peak, active)
            await asyncio.sleep(0.02)
            active -= 1
            return deps["root"] + delta

        return _worker

    def fan_in(deps):
        return deps["b1"] + deps["b2"] + deps["b3"] + deps["b4"]

    nodes = [
        dag_runner.TaskNode("root", root),
        dag_runner.TaskNode("b1", make_branch(1), deps=("root",)),
        dag_runner.TaskNode("b2", make_branch(2), deps=("root",)),
        dag_runner.TaskNode("b3", make_branch(3), deps=("root",)),
        dag_runner.TaskNode("b4", make_branch(4), deps=("root",)),
        dag_runner.TaskNode("join", fan_in, deps=("b1", "b2", "b3", "b4")),
    ]
    out = dag_runner.DAGRunner(nodes, max_concurrency=2).run_sync()
    assert out["status"] == "ok"
    assert peak <= 2
    assert out["results"]["join"] == 50
    json.dumps(out)  # Must be JSON-serializable


def test_retries_with_exponential_backoff_succeeds():
    attempts = {"count": 0}

    async def flaky():
        attempts["count"] += 1
        if attempts["count"] < 3:
            raise RuntimeError("transient")
        return "ok"

    out = dag_runner.DAGRunner(
        [dag_runner.TaskNode("flaky", flaky, retries=2, backoff_base=0.005)]
    ).run_sync()
    assert out["status"] == "ok"
    assert out["results"]["flaky"] == "ok"
    assert out["trace"]["flaky"]["attempts"] == 3


def test_timeout_and_downstream_skip_on_failure():
    async def slow():
        await asyncio.sleep(0.2)
        return "done"

    def downstream(deps):
        return deps["slow"]

    out = dag_runner.DAGRunner(
        [
            dag_runner.TaskNode("slow", slow, timeout=0.02, retries=0),
            dag_runner.TaskNode("downstream", downstream, deps=("slow",)),
        ]
    ).run_sync()
    assert out["status"] == "failed"
    assert out["trace"]["slow"]["status"] == "failed"
    assert "Timeout" in out["trace"]["slow"]["error"]
    assert out["trace"]["downstream"]["status"] == "skipped"
    assert sorted(out["failed_tasks"]) == ["downstream", "slow"]
