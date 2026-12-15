"""Pure-Python QUBO formulation and optimization lab (Brute Force, Simulated Annealing, 1-layer QAOA)."""

from __future__ import annotations

import argparse
import cmath
import json
import math
import random
from typing import Sequence


def _validate_qubo(Q: Sequence[Sequence[float]]) -> list[list[float]]:
    if not isinstance(Q, Sequence) or isinstance(Q, (str, bytes)) or len(Q) == 0:
        raise ValueError("QUBO matrix Q must be a non-empty square 2D sequence")
    n = len(Q)
    matrix: list[list[float]] = []
    for row in Q:
        if not isinstance(row, Sequence) or isinstance(row, (str, bytes)) or len(row) != n:
            raise ValueError("QUBO matrix Q must be square (n x n)")
        out_row: list[float] = []
        for val in row:
            if isinstance(val, bool) or not isinstance(val, (int, float)):
                raise ValueError("QUBO entries must be numeric")
            out_row.append(float(val))
        matrix.append(out_row)
    return matrix


def _normalize_bitstring(bitstring: Sequence[int] | str, n: int) -> list[int]:
    if isinstance(bitstring, str):
        if len(bitstring) != n or any(ch not in ("0", "1") for ch in bitstring):
            raise ValueError(f"bitstring must be a {n}-character string of '0' and '1'")
        return [int(ch) for ch in bitstring]
    if isinstance(bitstring, Sequence) and not isinstance(bitstring, (bytes, bytearray)):
        if len(bitstring) != n:
            raise ValueError(f"bitstring length must equal {n}")
        bits: list[int] = []
        for b in bitstring:
            if isinstance(b, bool) or b not in (0, 1):
                raise ValueError("bitstring elements must be 0 or 1")
            bits.append(int(b))
        return bits
    raise TypeError("bitstring must be a sequence of 0/1 ints or a binary string")


def _int_to_bits(state: int, n: int) -> list[int]:
    return [(state >> (n - 1 - i)) & 1 for i in range(n)]


def evaluate_qubo(Q: Sequence[Sequence[float]], bitstring: Sequence[int] | str) -> float:
    """Evaluate quadratic objective x^T Q x for binary vector x."""
    matrix = _validate_qubo(Q)
    n = len(matrix)
    x = _normalize_bitstring(bitstring, n)
    total = 0.0
    for i in range(n):
        if x[i] == 0:
            continue
        row = matrix[i]
        for j in range(n):
            if x[j]:
                total += row[j]
    return float(total)


def build_max_cut_qubo(
    num_nodes: int,
    edges: Sequence[tuple[int, int] | tuple[int, int, float]],
) -> list[list[float]]:
    """Build QUBO matrix minimizing -Cut(x) for weighted or unweighted Max-Cut."""
    if isinstance(num_nodes, bool) or not isinstance(num_nodes, int) or num_nodes < 1:
        raise ValueError("num_nodes must be an integer >= 1")

    Q = [[0.0] * num_nodes for _ in range(num_nodes)]
    for edge in edges:
        if len(edge) == 2:
            u, v = edge
            w = 1.0
        elif len(edge) == 3:
            u, v, w = edge
            w = float(w)
        else:
            raise ValueError("Each edge must be (u, v) or (u, v, weight)")
        if not (0 <= u < num_nodes and 0 <= v < num_nodes) or u == v:
            raise ValueError(f"Invalid edge ({u}, {v}) for {num_nodes} nodes")
        Q[u][u] -= w
        Q[v][v] -= w
        Q[u][v] += w
        Q[v][u] += w
    return Q


def build_task_allocation_qubo(
    costs: Sequence[Sequence[float]],
    penalty: float = 10.0,
) -> list[list[float]]:
    """Build QUBO assigning each task (row) to exactly one worker (column) with minimum cost."""
    if not costs or not costs[0]:
        raise ValueError("costs must be a non-empty 2D matrix")
    if penalty <= 0:
        raise ValueError("penalty must be > 0")

    num_tasks = len(costs)
    num_workers = len(costs[0])
    n = num_tasks * num_workers
    Q = [[0.0] * n for _ in range(n)]

    for t in range(num_tasks):
        if len(costs[t]) != num_workers:
            raise ValueError("costs matrix must be rectangular")
        for m in range(num_workers):
            idx = t * num_workers + m
            Q[idx][idx] += float(costs[t][m]) - penalty
            for m2 in range(num_workers):
                if m != m2:
                    idx2 = t * num_workers + m2
                    Q[idx][idx2] += penalty
    return Q


def solve_brute_force(Q: Sequence[Sequence[float]], max_n: int = 16) -> dict:
    """Exhaustively evaluate all 2^n bitstrings to find the exact QUBO optimum."""
    matrix = _validate_qubo(Q)
    n = len(matrix)
    if n > max_n:
        raise ValueError(f"Problem size {n} exceeds max_n={max_n} for brute-force search")

    best_bits: list[int] = [0] * n
    best_energy = float("inf")
    total_states = 1 << n

    for state in range(total_states):
        bits = _int_to_bits(state, n)
        energy = evaluate_qubo(matrix, bits)
        if energy < best_energy:
            best_energy = energy
            best_bits = bits

    return {
        "solver": "brute_force",
        "bitstring": best_bits,
        "energy": round(best_energy, 6),
        "evaluations": total_states,
    }


def solve_simulated_annealing(
    Q: Sequence[Sequence[float]],
    steps: int = 500,
    t_start: float = 5.0,
    t_end: float = 0.05,
    seed: int = 42,
) -> dict:
    """Approximate QUBO minimum using single-bit-flip Simulated Annealing."""
    matrix = _validate_qubo(Q)
    n = len(matrix)
    if isinstance(steps, bool) or not isinstance(steps, int) or steps < 1:
        raise ValueError("steps must be an integer >= 1")
    if t_end <= 0 or t_start < t_end:
        raise ValueError("Require t_start >= t_end > 0")

    rng = random.Random(seed)
    current = [rng.randint(0, 1) for _ in range(n)]
    current_energy = evaluate_qubo(matrix, current)
    best_bits = list(current)
    best_energy = current_energy

    ratio = t_end / t_start
    denom = max(steps - 1, 1)

    for step in range(steps):
        temp = t_start * (ratio ** (step / denom))
        flip_idx = rng.randrange(n)
        candidate = list(current)
        candidate[flip_idx] ^= 1
        cand_energy = evaluate_qubo(matrix, candidate)
        delta = cand_energy - current_energy
        if delta <= 0.0 or rng.random() < math.exp(-delta / temp):
            current = candidate
            current_energy = cand_energy
            if current_energy < best_energy:
                best_energy = current_energy
                best_bits = list(current)

    return {
        "solver": "simulated_annealing",
        "bitstring": best_bits,
        "energy": round(best_energy, 6),
        "steps": steps,
    }


def _apply_mixer_layer(state: list[complex], n: int, beta: float) -> list[complex]:
    """Apply product of single-qubit X-rotations exp(-i * beta * X_q) in-place."""
    c = math.cos(beta)
    s = -1j * math.sin(beta)
    dim = len(state)
    for q in range(n):
        stride = 1 << q
        step = stride << 1
        for base in range(0, dim, step):
            for offset in range(stride):
                i0 = base + offset
                i1 = i0 + stride
                a = state[i0]
                b = state[i1]
                state[i0] = c * a + s * b
                state[i1] = s * a + c * b
    return state


def solve_qaoa_1layer(
    Q: Sequence[Sequence[float]],
    gamma_grid: int = 12,
    beta_grid: int = 12,
    max_n: int = 12,
) -> dict:
    """Simulate a 1-layer QAOA circuit via pure-Python complex statevector grid search."""
    matrix = _validate_qubo(Q)
    n = len(matrix)
    if n > max_n:
        raise ValueError(f"Problem size {n} exceeds max_n={max_n} for QAOA statevector simulation")
    if gamma_grid < 1 or beta_grid < 1:
        raise ValueError("gamma_grid and beta_grid must be >= 1")

    dim = 1 << n
    energies = [evaluate_qubo(matrix, _int_to_bits(s, n)) for s in range(dim)]
    amp0 = 1.0 / math.sqrt(dim)

    best_exp = float("inf")
    best_gamma = 0.0
    best_beta = 0.0
    best_probs: list[float] = []

    for gi in range(1, gamma_grid + 1):
        gamma = math.pi * gi / gamma_grid
        phase_vec = [amp0 * cmath.exp(-1j * gamma * energies[s]) for s in range(dim)]
        for bi in range(1, beta_grid + 1):
            beta = (math.pi / 2.0) * bi / beta_grid
            state = list(phase_vec)
            _apply_mixer_layer(state, n, beta)
            probs = [abs(a) ** 2 for a in state]
            exp_val = sum(probs[s] * energies[s] for s in range(dim))
            if exp_val < best_exp:
                best_exp = exp_val
                best_gamma = gamma
                best_beta = beta
                best_probs = probs

    most_likely_state = max(range(dim), key=lambda s: best_probs[s])
    return {
        "solver": "qaoa_1layer",
        "bitstring": _int_to_bits(most_likely_state, n),
        "energy": round(energies[most_likely_state], 6),
        "expectation_value": round(best_exp, 6),
        "best_gamma": round(best_gamma, 6),
        "best_beta": round(best_beta, 6),
        "probability": round(best_probs[most_likely_state], 6),
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="QUBO & 1-Layer QAOA Optimization Demo")
    parser.add_argument("--problem", choices=["maxcut", "allocation"], default="maxcut")
    parser.add_argument("--solver", choices=["all", "bruteforce", "sa", "qaoa"], default="all")
    args = parser.parse_args(argv)

    if args.problem == "maxcut":
        Q = build_max_cut_qubo(4, [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2)])
    else:
        Q = build_task_allocation_qubo([[2.0, 9.0], [8.0, 1.5]], penalty=10.0)

    results: dict[str, dict] = {}
    if args.solver in ("all", "bruteforce"):
        results["brute_force"] = solve_brute_force(Q)
    if args.solver in ("all", "sa"):
        results["simulated_annealing"] = solve_simulated_annealing(Q)
    if args.solver in ("all", "qaoa"):
        results["qaoa_1layer"] = solve_qaoa_1layer(Q)

    print(json.dumps({"problem": args.problem, "n": len(Q), "solutions": results}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
