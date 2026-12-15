# ADR 001: Pure Python Core
Decision: flagship projects use standard library first, optional accelerators only when needed.
Reason: fast CI, easy review, no dependency risk. Trade-off: lower peak throughput than native code.
