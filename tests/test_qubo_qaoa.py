"""Comprehensive tests for projects/qubo-qaoa-lab/optimizer.py."""

from __future__ import annotations

import importlib.util
import json
import os
import pytest

_OPT_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "projects", "qubo-qaoa-lab", "optimizer.py")
)
_SPEC = importlib.util.spec_from_file_location("qubo_qaoa_lab_optimizer", _OPT_PATH)
optimizer = importlib.util.module_from_spec(_SPEC)
assert _SPEC and _SPEC.loader
_SPEC.loader.exec_module(optimizer)


def test_evaluate_qubo_list_and_string():
    Q = [[1.0, -2.0], [0.0, 3.0]]
    assert optimizer.evaluate_qubo(Q, [0, 0]) == 0.0
    assert optimizer.evaluate_qubo(Q, "11") == 2.0
    assert optimizer.evaluate_qubo(Q, [1, 0]) == 1.0
    with pytest.raises(ValueError):
        optimizer.evaluate_qubo(Q, "101")


def test_max_cut_qubo_triangle_and_square():
    # 4-cycle graph: max cut is 4 (e.g. [0,1,0,1] or [1,0,1,0]), energy = -4.0
    Q = optimizer.build_max_cut_qubo(4, [(0, 1), (1, 2), (2, 3), (3, 0)])
    bf = optimizer.solve_brute_force(Q)
    assert bf["energy"] == -4.0
    assert bf["bitstring"] in ([0, 1, 0, 1], [1, 0, 1, 0])
    assert bf["evaluations"] == 16


def test_task_allocation_qubo_selects_min_cost_valid_assignment():
    costs = [[1.0, 8.0], [9.0, 2.0]]
    Q = optimizer.build_task_allocation_qubo(costs, penalty=20.0)
    bf = optimizer.solve_brute_force(Q)
    # Task 0 -> worker 0 (bit 0 = 1, bit 1 = 0), Task 1 -> worker 1 (bit 2 = 0, bit 3 = 1)
    assert bf["bitstring"] == [1, 0, 0, 1]
    assert bf["energy"] == pytest.approx(1.0 + 2.0 - 40.0)


def test_simulated_annealing_finds_optimal_cut():
    Q = optimizer.build_max_cut_qubo(4, [(0, 1), (1, 2), (2, 3), (3, 0)])
    sa = optimizer.solve_simulated_annealing(Q, steps=400, seed=42)
    assert sa["energy"] == -4.0
    assert sa["bitstring"] in ([0, 1, 0, 1], [1, 0, 1, 0])


def test_qaoa_1layer_statevector_max_cut():
    Q = optimizer.build_max_cut_qubo(4, [(0, 1), (1, 2), (2, 3), (3, 0)])
    qaoa = optimizer.solve_qaoa_1layer(Q, gamma_grid=12, beta_grid=12)
    assert qaoa["energy"] == -4.0
    assert qaoa["expectation_value"] < -2.5
    assert qaoa["probability"] > 0.25


def test_solver_size_guards():
    Q_big = [[0.0] * 5 for _ in range(5)]
    with pytest.raises(ValueError):
        optimizer.solve_brute_force(Q_big, max_n=4)
    with pytest.raises(ValueError):
        optimizer.solve_qaoa_1layer(Q_big, max_n=4)


def test_cli_demo_outputs_valid_json(capsys):
    rc = optimizer.main(["--problem", "maxcut", "--solver", "all"])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["problem"] == "maxcut"
    assert set(payload["solutions"].keys()) == {"brute_force", "simulated_annealing", "qaoa_1layer"}
