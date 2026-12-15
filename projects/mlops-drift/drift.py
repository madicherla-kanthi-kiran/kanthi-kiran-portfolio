"""Model drift and calibration checks: PSI, KS statistic, ECE, rollback gate.

PSI > 0.2 or KS > 0.2 is treated as significant drift; ECE measures how far
predicted probabilities are from observed frequencies. `drift_report`
combines them into one pass / warn / rollback decision.
"""
import math


def _quantile_edges(data, buckets):
    ordered = sorted(data)
    return [ordered[min(len(ordered) - 1, i * len(ordered) // buckets)]
            for i in range(1, buckets)]


def _distribution(data, edges):
    counts = [0] * (len(edges) + 1)
    for x in data:
        counts[sum(1 for e in edges if x > e)] += 1
    total = len(data) + len(counts)  # Laplace smoothing, avoids log(0)
    return [(c + 1) / total for c in counts]


def psi(expected, actual, buckets=10):
    """Population Stability Index using expected-data quantile buckets."""
    if not expected or not actual:
        raise ValueError("empty input")
    edges = _quantile_edges(expected, buckets)
    e = _distribution(expected, edges)
    a = _distribution(actual, edges)
    return round(sum((ai - ei) * math.log(ai / ei) for ei, ai in zip(e, a)), 4)


def ks_statistic(expected, actual):
    """Two-sample Kolmogorov-Smirnov statistic (max CDF gap)."""
    if not expected or not actual:
        raise ValueError("empty input")
    e, a = sorted(expected), sorted(actual)
    gap = 0.0
    for p in sorted(set(e + a)):
        ce = sum(1 for x in e if x <= p) / len(e)
        ca = sum(1 for x in a if x <= p) / len(a)
        gap = max(gap, abs(ce - ca))
    return round(gap, 4)


def expected_calibration_error(probabilities, labels, buckets=10):
    """ECE: weighted gap between confidence and accuracy per bucket."""
    if len(probabilities) != len(labels) or not probabilities:
        raise ValueError("probabilities and labels must match and be non-empty")
    total = 0.0
    for b in range(buckets):
        lo, hi = b / buckets, (b + 1) / buckets
        idx = [i for i, p in enumerate(probabilities)
               if lo <= p < hi or (b == buckets - 1 and p == 1.0)]
        if not idx:
            continue
        confidence = sum(probabilities[i] for i in idx) / len(idx)
        accuracy = sum(labels[i] for i in idx) / len(idx)
        total += len(idx) / len(probabilities) * abs(confidence - accuracy)
    return round(total, 4)


def drift_report(expected, actual, probabilities=None, labels=None):
    p = psi(expected, actual)
    ks = ks_statistic(expected, actual)
    ece = (expected_calibration_error(probabilities, labels)
           if probabilities is not None and labels is not None else None)
    if p > 0.2 or ks > 0.2 or (ece is not None and ece > 0.1):
        decision = "rollback"
    elif p > 0.1 or ks > 0.1 or (ece is not None and ece > 0.05):
        decision = "warn"
    else:
        decision = "pass"
    return {"psi": p, "ks": ks, "ece": ece, "decision": decision}


if __name__ == "__main__":
    import random
    rng = random.Random(1)
    base = [rng.gauss(0, 1) for _ in range(500)]
    stable = [rng.gauss(0, 1) for _ in range(500)]
    shifted = [rng.gauss(1.5, 1) for _ in range(500)]
    print("stable:", drift_report(base, stable))
    print("shifted:", drift_report(base, shifted))
