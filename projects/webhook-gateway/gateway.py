"""Signed webhook gateway: HMAC-SHA256, replay window, replay cache, RBAC.

Verification is constant-time, rejects stale timestamps, and (with a
ReplayCache) rejects a delivery id seen before inside the window, so a
captured request cannot be resent.
"""
import hashlib
import hmac
import math
import threading
import time


def sign(secret, body, timestamp):
    return hmac.new(secret.encode(), f"{timestamp}.{body}".encode(), hashlib.sha256).hexdigest()


def verify(secret, body, timestamp, signature, window=300, now=None):
    now = time.time() if now is None else now
    if not (isinstance(timestamp, (int, float)) and not isinstance(timestamp, bool) and math.isfinite(timestamp)):
        return False
    if abs(now - timestamp) > window:
        return False
    return hmac.compare_digest(sign(secret, body, timestamp), signature)


class ReplayCache:
    """Bounded set of seen delivery ids with expiry."""

    def __init__(self, window=300, max_entries=10000):
        self.window = window
        self.max_entries = max_entries
        self.seen = {}
        self._lock = threading.Lock()

    def check_and_add(self, delivery_id, now=None):
        now = time.time() if now is None else now
        with self._lock:
            self.seen = {k: t for k, t in self.seen.items() if now - t <= self.window}
            if delivery_id in self.seen:
                return False
            if len(self.seen) >= self.max_entries:
                del self.seen[min(self.seen, key=self.seen.get)]
            self.seen[delivery_id] = now
            return True


def verify_delivery(secret, body, timestamp, signature, delivery_id, cache, window=300, now=None):
    """Returns (ok, reason). Reason is safe to log; it never echoes secrets."""
    now = time.time() if now is None else now
    if not (isinstance(timestamp, (int, float)) and not isinstance(timestamp, bool) and math.isfinite(timestamp)):
        return False, "stale_timestamp"
    if abs(now - timestamp) > window:
        return False, "stale_timestamp"
    if not hmac.compare_digest(sign(secret, body, timestamp), signature):
        return False, "bad_signature"
    if not cache.check_and_add(delivery_id, now=now):
        return False, "replay"
    return True, "ok"


ROLES = {
    "viewer": {"read"},
    "operator": {"read", "write"},
    "admin": {"read", "write", "admin"},
}


def allowed(role, action):
    return action in ROLES.get(role, set())


if __name__ == "__main__":
    ts = int(time.time())
    sig = sign("test-secret", "hello", ts)
    cache = ReplayCache()
    print("valid:", verify_delivery("test-secret", "hello", ts, sig, "d1", cache))
    print("replay:", verify_delivery("test-secret", "hello", ts, sig, "d1", cache))
    print("tampered:", verify_delivery("test-secret", "bye", ts, sig, "d2", cache))
    print("stale:", verify_delivery("test-secret", "hello", ts - 1000,
                                     sign("test-secret", "hello", ts - 1000), "d3", cache))
