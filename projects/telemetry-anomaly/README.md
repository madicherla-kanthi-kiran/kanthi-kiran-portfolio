# Streaming Telemetry Anomaly Pipeline

## Problem
Endless metric streams need anomaly detection with flat memory and no
false alarms while the detector is still learning normal behaviour.

## Architecture
- `Detector` — EWMA mean/variance, warmup period before alerting, sample
  judged against statistics from before it arrived
- `RingBuffer` — fixed capacity, oldest values drop (bounded backpressure),
  drops counted
- `percentile` — p50/p95/p99 of buffered values
- `benchmark` — throughput and percentile measurement with injected spikes

## Measured output (`python3 anomaly.py`)
50,000 samples, 4 injected spikes all detected, ~1.49M samples/sec,
buffer held at 1,000 with 49,000 counted drops, p50=103, p95=106, p99=106.

## Quickstart
```bash
python3 anomaly.py
```
