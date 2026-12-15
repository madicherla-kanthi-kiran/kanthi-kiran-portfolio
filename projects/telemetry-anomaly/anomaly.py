"""Streaming telemetry anomaly detection: EWMA mean/variance, bounded buffer.

The detector warms up before alerting, so early samples cannot false-fire.
A bounded ring buffer keeps memory flat on an endless stream, and
percentiles report p50/p95/p99 of what was actually seen.
"""
import math
import time
from collections import deque


class Detector:
    def __init__(self, alpha=0.3, warmup=5, threshold=3.0):
        if not 0 < alpha <= 1:
            raise ValueError("alpha must be in (0, 1]")
        self.alpha = alpha
        self.warmup = warmup
        self.threshold = threshold
        self.mean = None
        self.var = 0.0
        self.count = 0

    def update(self, x):
        self.count += 1
        if self.mean is None:
            self.mean = x
            return False
        diff = x - self.mean
        std = math.sqrt(self.var) if self.var > 0 else 0.0
        anomaly = self.count > self.warmup and std > 0 and abs(diff) > self.threshold * std
        self.mean += self.alpha * diff
        self.var = (1 - self.alpha) * (self.var + self.alpha * diff * diff)
        return anomaly


class RingBuffer:
    """Fixed-capacity buffer; oldest values drop out (backpressure by design)."""

    def __init__(self, capacity=1000):
        self.values = deque(maxlen=capacity)
        self.dropped = 0

    def push(self, x):
        if len(self.values) == self.values.maxlen:
            self.dropped += 1
        self.values.append(x)


def percentile(values, q):
    if not values:
        raise ValueError("empty input")
    ordered = sorted(values)
    rank = min(len(ordered) - 1, max(0, math.ceil(q / 100 * len(ordered)) - 1))
    return ordered[rank]


def benchmark(n=50000):
    detector = Detector()
    buffer = RingBuffer(capacity=1000)
    anomalies = 0
    start = time.perf_counter()
    for i in range(n):
        x = 100 + (i % 7)
        if i and i % 10000 == 0:
            x = 500
        buffer.push(x)
        anomalies += detector.update(x)
    seconds = time.perf_counter() - start
    kept = list(buffer.values)
    return {
        "samples": n,
        "anomalies": anomalies,
        "throughput_per_sec": round(n / seconds),
        "p50": percentile(kept, 50),
        "p95": percentile(kept, 95),
        "p99": percentile(kept, 99),
        "buffered": len(kept),
        "dropped": buffer.dropped,
    }


if __name__ == "__main__":
    d = Detector()
    print([d.update(x) for x in [10, 10, 11, 10, 10, 11, 10, 50]])
    print(benchmark())
