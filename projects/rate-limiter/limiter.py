"""Token bucket rate limiter for APIs."""
import time
class RateLimiter:
    def __init__(self, rate, capacity):
        self.rate, self.capacity = rate, capacity
        self.tokens, self.updated = capacity, time.monotonic()
    def allow(self, cost=1):
        now = time.monotonic()
        self.tokens = min(self.capacity, self.tokens + (now - self.updated) * self.rate)
        self.updated = now
        if self.tokens >= cost:
            self.tokens -= cost; return True
        return False
if __name__ == "__main__":
    limiter = RateLimiter(rate=2, capacity=3)
    print([limiter.allow() for _ in range(5)])
