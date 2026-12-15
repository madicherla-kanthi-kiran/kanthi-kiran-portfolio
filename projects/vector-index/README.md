# Vector Index — Exact Search + Int8 Quantization

## Problem
Embedding search needs memory. Float64 vectors are exact but heavy; a
quantized index should prove its recall cost instead of hiding it.

## Architecture
- `search` — exact top-k cosine similarity (ground truth)
- `quantize` / `dequantize` — scalar int8 codes + one scale per vector
- `QuantizedIndex` — stores codes, scores dequantized vectors
- `recall_at_k` — fraction of exact top-k the quantized index recovers
- `benchmark` — reproducible recall / latency / memory measurement

## Measured benchmark (this repo, `python3 index.py`)
2,000 vectors, dim 32, k=10: recall@10 = 1.0, memory 512,000 -> 80,000 bytes
(6.4x smaller). In pure Python the quantized path is slower per query
(dequantization cost), so the win here is memory, not speed — stated plainly.

## Quickstart
```bash
python3 index.py
python3 -m unittest tests.test_advanced_projects  # from repo root
```
