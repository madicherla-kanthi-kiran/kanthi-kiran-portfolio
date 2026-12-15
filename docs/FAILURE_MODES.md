# Failure Modes
- Malformed input: validate types and return clear errors.
- Cyclic DAG: detect no ready tasks and raise cycle error.
- Burst traffic: rate limiter rejects excess requests.
- Tampered webhook: HMAC verification fails closed.
- Missing assets: portfolio links verified before deploy.
- Drifted model data: PSI gate flags distribution shift.
