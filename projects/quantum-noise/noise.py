"""Noisy quantum expectation values: depolarizing and bit-flip channels.

A single-qubit state is kept as measurement probabilities (p0, p1).
Depolarizing noise mixes the state toward the maximally mixed state;
bit-flip noise swaps probability mass. Expectation of Z is p0 - p1, so
both channels show exactly how noise shrinks a measured signal.
"""
import math


def _check(probabilities, rate):
    if len(probabilities) != 2 or abs(sum(probabilities) - 1.0) > 1e-9:
        raise ValueError("probabilities must be (p0, p1) summing to 1")
    if not 0.0 <= rate <= 1.0:
        raise ValueError("noise rate must be in [0, 1]")


def expectation_z(probabilities):
    return round(probabilities[0] - probabilities[1], 6)


def depolarizing(probabilities, rate):
    _check(probabilities, rate)
    return tuple((1 - rate) * p + rate * 0.5 for p in probabilities)


def bit_flip(probabilities, rate):
    _check(probabilities, rate)
    p0, p1 = probabilities
    return ((1 - rate) * p0 + rate * p1, (1 - rate) * p1 + rate * p0)


def noisy_expectation(ideal, noise_rate):
    """Depolarizing shrinkage of an ideal expectation value."""
    if not 0.0 <= noise_rate <= 1.0:
        raise ValueError("noise rate must be in [0, 1]")
    return round(ideal * (1 - noise_rate), 4)


def ry_probabilities(theta):
    """Measurement probabilities after an Ry(theta) rotation on |0>."""
    return (math.cos(theta / 2) ** 2, math.sin(theta / 2) ** 2)


def benchmark(theta=0.7, rates=(0.0, 0.01, 0.05, 0.1, 0.2)):
    ideal = ry_probabilities(theta)
    return [{
        "rate": rate,
        "ideal_z": expectation_z(ideal),
        "depolarizing_z": expectation_z(depolarizing(ideal, rate)),
        "bit_flip_z": expectation_z(bit_flip(ideal, rate)),
    } for rate in rates]


if __name__ == "__main__":
    for row in benchmark():
        print(row)
