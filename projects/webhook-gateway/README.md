# Zero-Trust Signed Webhook Gateway

## Problem
Webhook endpoints get forged and replayed. A captured valid request must
not work twice, and stale requests must die.

## Architecture
- `sign` / `verify` — HMAC-SHA256 over `timestamp.body`, constant-time compare
- Replay window — timestamps older than 300s are rejected
- `ReplayCache` — bounded, expiring set of delivery ids; second use rejected
- `verify_delivery` — returns `(ok, reason)` with log-safe reasons
  (`ok`, `replay`, `bad_signature`, `stale_timestamp`), never echoing secrets
- `allowed` — small RBAC role check (viewer / operator / admin)

## Measured output (`python3 gateway.py`)
valid `(True, 'ok')` · replay `(False, 'replay')` ·
tampered `(False, 'bad_signature')` · stale `(False, 'stale_timestamp')`

## Quickstart
```bash
python3 gateway.py
```
