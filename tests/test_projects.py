import importlib.util
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "projects", "ai-resume-analyzer"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "projects", "mini-rag-search"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "projects", "rate-limiter"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "projects", "password-strength"))

from analyze import analyze
from checker import check
from limiter import RateLimiter
from rag import search


def _load(rel_path: str, module_name: str):
    full = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", rel_path))
    spec = importlib.util.spec_from_file_location(module_name, full)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


qubo_opt = _load("projects/qubo-optimizer/optimizer.py", "qubo_optimizer_optimizer")
quantum_sim = _load("projects/quantum-circuit-simulator/simulator.py", "quantum_circuit_simulator_simulator")


def test_resume_match():
    assert analyze("python react", "python react docker")["missing_skills"] == ["docker"]


def test_rag_ranking():
    assert search(["machine learning", "cooking"], "machine learning")[0]["doc"] == 0


def test_rate_limiter():
    limiter = RateLimiter(rate=0, capacity=2)
    assert [limiter.allow() for _ in range(3)] == [True, True, False]


def test_password():
    assert check("MyPass@12345")["level"] == "strong"


def test_qubo():
    edges = [(0, 1, 1), (1, 2, 1), (2, 0, 1), (2, 3, 2)]
    exact_bits, exact_val = qubo_opt.exact(edges, 4)
    sa_bits, sa_val = qubo_opt.anneal(edges, 4, steps=2000, seed=42)
    assert len(exact_bits) == 4
    assert exact_val == 4
    assert len(sa_bits) == 4
    assert sa_val == 4


def test_bell():
    probs = quantum_sim.probabilities(quantum_sim.bell_state())
    assert probs == {"00": 0.5, "01": 0.0, "10": 0.0, "11": 0.5}
