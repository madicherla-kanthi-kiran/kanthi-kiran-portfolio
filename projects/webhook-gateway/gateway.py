"""HMAC signed webhook verification with replay window."""
import hashlib, hmac, time
def sign(secret, body, timestamp):
    return hmac.new(secret.encode(), f"{timestamp}.{body}".encode(), hashlib.sha256).hexdigest()
def verify(secret, body, timestamp, signature, window=300):
    if abs(time.time()-timestamp)>window: return False
    return hmac.compare_digest(sign(secret,body,timestamp), signature)
if __name__=="__main__":
    ts=int(time.time()); sig=sign("test-secret","hello",ts)
    print("valid:",verify("test-secret","hello",ts,sig),"tampered:",verify("test-secret","bye",ts,sig))
