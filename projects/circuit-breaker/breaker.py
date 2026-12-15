"""Circuit breaker: CLOSED, OPEN, HALF_OPEN states."""
import time
class CircuitBreaker:
    def __init__(self, failure_threshold=3, reset_timeout=30):
        self.threshold=failure_threshold; self.timeout=reset_timeout
        self.failures=0; self.state="CLOSED"; self.opened_at=0
    def call(self, fn):
        if self.state=="OPEN":
            if time.time()-self.opened_at>=self.timeout: self.state="HALF_OPEN"
            else: raise RuntimeError("Circuit open")
        try:
            result=fn(); self.failures=0; self.state="CLOSED"; return result
        except Exception:
            self.failures+=1
            if self.failures>=self.threshold: self.state="OPEN"; self.opened_at=time.time()
            raise
if __name__=="__main__":
    breaker=CircuitBreaker(2,1)
    for _ in range(2):
        try: breaker.call(lambda: (_ for _ in ()).throw(ValueError("fail")))
        except Exception: pass
    print("state:",breaker.state)
