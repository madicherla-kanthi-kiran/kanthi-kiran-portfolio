# Benchmarks

Measured locally on 2026-12-21 (Python 3.12, single machine, synthetic/local workloads). These are reproducibility checks, not production capacity claims; rerun the command on your hardware before quoting a number.

`python scripts/run_benchmarks.py` — total `192.137 ms` across the bundled project modules on 2026-12-21. Highlights from that run: vector index recall@10 `0.99` over 400 vectors (compression ratio 6.4), circuit breaker trips once and recovers CLOSED, rate limiter admits 20 burst + 10 refill, quantum simulator Bell-state probabilities 0.5/0.5. Test suite: `72 passed in 1.88s`. Link audit: `python scripts/audit_links.py`.
