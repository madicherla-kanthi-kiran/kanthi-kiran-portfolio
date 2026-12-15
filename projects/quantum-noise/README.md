# Noisy Quantum Expectation Benchmark

## Problem
Real quantum hardware noise shrinks measured expectation values. This
simulator shows exactly how two standard noise channels shrink the signal.

## Architecture
- State as measurement probabilities `(p0, p1)`; expectation of Z is `p0 - p1`
- `depolarizing` — mixes toward the maximally mixed state
- `bit_flip` — swaps probability mass with the given rate
- `ry_probabilities` — ideal Ry(theta) rotation on |0>
- `benchmark` — ideal vs noisy Z across noise rates, inputs validated

## Measured output (`python3 noise.py`, theta=0.7, ideal Z=0.764842)
At rate 0.10: depolarizing Z = 0.688358, bit-flip Z = 0.611874.
At rate 1.0 depolarizing gives Z = 0 — signal fully destroyed, as theory says.

## Quickstart
```bash
python3 noise.py
```
