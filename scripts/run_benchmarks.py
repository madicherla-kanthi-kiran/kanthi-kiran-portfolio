"""Run deterministic micro-benchmarks across core and advanced portfolio modules."""

from __future__ import annotations

import importlib.util
import json
import os
import sys
import time
from typing import Any, Callable

_REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def _load(rel_path: str, module_name: str):
    full = os.path.abspath(os.path.join(_REPO_ROOT, rel_path))
    spec = importlib.util.spec_from_file_location(module_name, full)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    sys.modules[module_name] = mod
    spec.loader.exec_module(mod)
    return mod


rag_mod = _load("projects/mini-rag-search/rag.py", "bench_rag")
vision_mod = _load("projects/defect-detector/detect.py", "bench_vision")
qubo_mod = _load("projects/qubo-qaoa-lab/optimizer.py", "bench_qubo")
vector_mod = _load("projects/vector-index/index.py", "bench_vector")
breaker_mod = _load("projects/circuit-breaker/breaker.py", "bench_breaker")
limiter_mod = _load("projects/rate-limiter/limiter.py", "bench_limiter")
attention_mod = _load("projects/attention-from-scratch/attention.py", "bench_attention")
quantum_mod = _load("projects/quantum-circuit-simulator/simulator.py", "bench_quantum")


def _timed(name: str, module: str, fn: Callable[[], dict[str, Any]]) -> dict[str, Any]:
    start = time.perf_counter()
    metrics = fn()
    elapsed_ms = round((time.perf_counter() - start) * 1000.0, 3)
    return {
        "benchmark": name,
        "module": module,
        "elapsed_ms": elapsed_ms,
        "metrics": metrics,
    }


def _bench_rag() -> dict[str, Any]:
    docs = [
        "Hybrid RAG search fuses Okapi BM25 lexical scoring with TF-IDF cosine via RRF.",
        "Fabric defect inspection applies 3x3 Sobel gradients, Otsu thresholding, and BFS.",
        "QUBO optimization compares brute force ground truth against QAOA statevectors.",
        "Circuit breakers isolate failing downstream dependencies using sliding windows.",
        "Python AST SAST scanners detect eval, shell=True, weak hashes, and secrets.",
    ] * 10
    ranked = rag_mod.search(docs, "BM25 TF-IDF RRF hybrid retrieval", top=5, mode="hybrid")
    eval_metrics = rag_mod.evaluate_retrieval([r["doc"] for r in ranked], [0, 5, 10, 15, 20], k=5)
    return {
        "corpus_docs": len(docs),
        "top_doc": ranked[0]["doc"],
        "ndcg_at_5": eval_metrics["ndcg_at_k"],
    }


def _bench_vision() -> dict[str, Any]:
    frame = vision_mod.generate_synthetic_fabric(width=64, height=64, seed=42)
    report = vision_mod.inspect_matrix(frame)
    return {
        "resolution": "64x64",
        "grade": report["grade"],
        "defect_regions": report["defect_regions"],
        "defect_area_percent": report["defect_area_percent"],
    }


def _bench_qubo() -> dict[str, Any]:
    Q = qubo_mod.build_max_cut_qubo(4, [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2)])
    bf = qubo_mod.solve_brute_force(Q)
    sa = qubo_mod.solve_simulated_annealing(Q, steps=300, seed=42)
    qaoa = qubo_mod.solve_qaoa_1layer(Q, gamma_grid=10, beta_grid=10)
    return {
        "exact_energy": bf["energy"],
        "sa_energy": sa["energy"],
        "qaoa_expectation": qaoa["expectation_value"],
    }


def _bench_vector() -> dict[str, Any]:
    res = vector_mod.benchmark(n=400, dim=32, queries=10, k=10, seed=1)
    return {
        "vectors": res["vectors"],
        "recall_at_10": res["recall_at_k"],
        "compression_ratio": round(res["float64_bytes"] / res["quantized_bytes"], 2),
    }


def _bench_circuit_breaker() -> dict[str, Any]:
    now = [0.0]
    breaker = breaker_mod.CircuitBreaker(3, 10.0, clock=lambda: now[0])
    ok_count = 0
    for _ in range(500):
        if breaker.call(lambda: True):
            ok_count += 1
    for _ in range(3):
        try:
            breaker.call(lambda: (_ for _ in ()).throw(RuntimeError("down")))
        except RuntimeError:
            pass
    tripped_state = breaker.state
    now[0] += 11.0
    breaker.call(lambda: "p1")
    breaker.call(lambda: "p2")
    return {
        "ok_calls": ok_count,
        "tripped_state": tripped_state,
        "recovered_state": breaker.state,
        "trips": breaker.stats()["trips"],
    }


def _bench_rate_limiter() -> dict[str, Any]:
    now = [0.0]
    bucket = limiter_mod.TokenBucket(rate=10.0, capacity=20.0, clock_fn=lambda: now[0])
    allowed_burst = sum(1 for _ in range(30) if bucket.allow())
    now[0] += 1.0
    allowed_after_refill = sum(1 for _ in range(15) if bucket.allow())
    return {
        "burst_allowed": allowed_burst,
        "refill_allowed": allowed_after_refill,
    }


def _bench_attention() -> dict[str, Any]:
    Q = [[1.0, 0.0, 0.5, 0.0] for _ in range(8)]
    K = [[1.0, 0.0, 0.5, 0.0], [0.0, 1.0, 0.0, 0.5]] * 4
    V = [[10.0, 0.0], [0.0, 20.0]] * 4
    out = attention_mod.attention(Q, K, V)
    return {
        "seq_len": len(out),
        "head_dim": len(out[0]),
        "row0_col0": round(out[0][0], 3),
    }


def _bench_quantum() -> dict[str, Any]:
    probs = quantum_mod.probabilities(quantum_mod.bell_state())
    return {"bell_probs": probs}


def run_all() -> dict[str, Any]:
    suite = [
        ("RAG Hybrid Search", "projects/mini-rag-search/rag.py", _bench_rag),
        ("VisionGuard CV", "projects/defect-detector/detect.py", _bench_vision),
        ("QUBO / QAOA Lab", "projects/qubo-qaoa-lab/optimizer.py", _bench_qubo),
        ("Vector Index (Int8)", "projects/vector-index/index.py", _bench_vector),
        ("Circuit Breaker", "projects/circuit-breaker/breaker.py", _bench_circuit_breaker),
        ("Rate Limiter", "projects/rate-limiter/limiter.py", _bench_rate_limiter),
        ("Attention Scratch", "projects/attention-from-scratch/attention.py", _bench_attention),
        ("Quantum Simulator", "projects/quantum-circuit-simulator/simulator.py", _bench_quantum),
    ]
    results = [_timed(name, mod, fn) for name, mod, fn in suite]
    total_ms = round(sum(r["elapsed_ms"] for r in results), 3)
    return {"benchmarks": results, "total_ms": total_ms}


def main() -> int:
    report = run_all()
    print("| Benchmark | Time (ms) | Summary Metrics |")
    print("|---|---:|---|")
    for row in report["benchmarks"]:
        summary = ", ".join(f"{k}={v}" for k, v in row["metrics"].items())
        print(f"| {row['benchmark']} | {row['elapsed_ms']:.3f} | {summary} |")
    print(f"\nTotal benchmark time: {report['total_ms']:.3f} ms\n")
    print("JSON_METRICS:")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
