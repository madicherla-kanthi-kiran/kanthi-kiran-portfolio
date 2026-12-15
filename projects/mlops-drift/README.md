# MLOps Drift, Calibration & Rollback Gate

## Problem
A deployed model silently degrades when live data drifts from training data
or its probabilities stop matching reality. This gate decides pass / warn /
rollback from measured statistics.

## Architecture
- `psi` — Population Stability Index, quantile buckets from expected data,
  Laplace smoothing so empty buckets never produce log(0)
- `ks_statistic` — two-sample Kolmogorov-Smirnov max CDF gap
- `expected_calibration_error` — confidence vs accuracy gap per bucket
- `drift_report` — PSI/KS > 0.2 or ECE > 0.1 means rollback

## Measured output (`python3 drift.py`)
- Stable data: PSI 0.0461, KS 0.094, decision `pass`
- Shifted data (+1.5 sigma): PSI 1.7043, KS 0.544, decision `rollback`

## Quickstart
```bash
python3 drift.py
```
