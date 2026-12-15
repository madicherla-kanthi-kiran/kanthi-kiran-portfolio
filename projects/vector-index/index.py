"""Vector search: exact cosine, int8 scalar quantization, recall benchmark.

Exact search is the ground truth. The quantized index stores each vector as
int8 codes plus one scale, trading a little recall for ~8x less memory than
float64. `recall_at_k` measures that trade-off instead of guessing it.
"""
import math
import random
import time


def cosine(a, b):
    if len(a) != len(b):
        raise ValueError("dimension mismatch")
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


def search(vectors, query, k=3):
    """Exact top-k indices by cosine similarity."""
    if k <= 0:
        return []
    return sorted(range(len(vectors)), key=lambda i: -cosine(vectors[i], query))[:k]


def quantize(vector):
    """Scalar int8 quantization. Returns (codes, scale)."""
    peak = max((abs(x) for x in vector), default=0.0)
    scale = peak / 127.0 if peak else 1.0
    codes = [max(-127, min(127, round(x / scale))) for x in vector]
    return codes, scale


def dequantize(codes, scale):
    return [c * scale for c in codes]


class QuantizedIndex:
    """In-memory index over int8 codes; scores dequantized vectors."""

    def __init__(self, vectors):
        self.codes = []
        self.scales = []
        for v in vectors:
            codes, scale = quantize(v)
            self.codes.append(codes)
            self.scales.append(scale)
        self.dim = len(vectors[0]) if vectors else 0

    def memory_bytes(self):
        return sum(len(c) for c in self.codes) + 8 * len(self.scales)

    def search(self, query, k=3):
        approx = [dequantize(c, s) for c, s in zip(self.codes, self.scales)]
        return search(approx, query, k)


def recall_at_k(vectors, queries, k=10):
    """Fraction of exact top-k recovered by the quantized index."""
    index = QuantizedIndex(vectors)
    hits = 0
    for q in queries:
        exact = set(search(vectors, q, k))
        hits += len(exact & set(index.search(q, k)))
    return hits / (len(queries) * k) if queries and k else 0.0


def benchmark(n=2000, dim=32, queries=20, k=10, seed=1):
    rng = random.Random(seed)
    vectors = [[rng.gauss(0, 1) for _ in range(dim)] for _ in range(n)]
    qs = [[rng.gauss(0, 1) for _ in range(dim)] for _ in range(queries)]
    index = QuantizedIndex(vectors)
    start = time.perf_counter()
    for q in qs:
        search(vectors, q, k)
    exact_ms = (time.perf_counter() - start) * 1000 / queries
    start = time.perf_counter()
    for q in qs:
        index.search(q, k)
    quant_ms = (time.perf_counter() - start) * 1000 / queries
    return {
        "vectors": n, "dim": dim, "k": k,
        "recall_at_k": round(recall_at_k(vectors, qs, k), 4),
        "exact_ms_per_query": round(exact_ms, 3),
        "quantized_ms_per_query": round(quant_ms, 3),
        "float64_bytes": n * dim * 8,
        "quantized_bytes": index.memory_bytes(),
    }


if __name__ == "__main__":
    print(benchmark())
