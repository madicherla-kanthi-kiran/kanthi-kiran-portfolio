import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "projects", "ai-resume-analyzer"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "projects", "mini-rag-search"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "projects", "rate-limiter"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "projects", "password-strength"))
from analyze import analyze
from rag import search
from limiter import RateLimiter
from checker import check
def test_resume_match():
    assert analyze("python react", "python react docker")["missing_skills"] == ["docker"]
def test_rag_ranking():
    assert search(["machine learning", "cooking"], "machine learning")[0]["doc"] == 0
def test_rate_limiter():
    limiter = RateLimiter(rate=0, capacity=2)
    assert [limiter.allow() for _ in range(3)] == [True, True, False]
def test_password():
    assert check("MyPass@12345")["level"] == "strong"
