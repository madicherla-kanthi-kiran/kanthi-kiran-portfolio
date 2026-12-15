"""Run quick deterministic benchmarks for flagship projects."""
import sys, os, time
root = os.path.join(os.path.dirname(__file__), "..", "projects")
for name in ["mini-rag-search","rate-limiter","quantum-circuit-simulator","ml-from-scratch","attention-from-scratch"]:
    sys.path.insert(0, os.path.join(root, name))
from rag import search
from limiter import RateLimiter
from simulator import bell_state, probabilities
from logistic import LogisticRegression
from attention import attention
def timed(label, fn):
    start=time.perf_counter(); result=fn(); ms=(time.perf_counter()-start)*1000
    print(f"| {label} | {result} | {ms:.2f} ms |")
print("| Benchmark | Result | Time |")
print("|---|---|---|")
timed("RAG ranking", lambda: search(["machine learning python","cooking food"],"machine learning")[0]["doc"])
timed("Rate limiter burst", lambda: [RateLimiter(0,3).allow() for _ in range(1)][0])
timed("Quantum Bell state", lambda: probabilities(bell_state()))
timed("Logistic regression", lambda: LogisticRegression(epochs=200).fit([[0,0],[1,1]],[0,1]).predict([[1,1]]))
timed("Attention", lambda: [[round(x,2) for x in r] for r in attention([[1,0]],[[1,0],[0,1]],[[10,0],[0,20]])])
