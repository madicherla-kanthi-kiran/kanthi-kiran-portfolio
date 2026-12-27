"""Local tests for Jarvis brain. Run: python3 -m unittest backend.test_brain
from portfolio-repo/, or python3 backend/test_brain.py. No network, no keys."""
import os
import sys
import unittest
import urllib.error

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brain  # noqa: E402


def fake_post_factory(responses):
    calls = []

    def post(url, payload, headers, timeout=20):
        calls.append(url)
        for marker, result in responses.items():
            if marker in url:
                if isinstance(result, Exception):
                    raise result
                return result
        raise AssertionError("unexpected url " + url)

    post.calls = calls
    return post


OPENAI_OK = {"choices": [{"message": {"content": "hello from lane"}}]}


class BrainTest(unittest.TestCase):
    def test_groq_first(self):
        post = fake_post_factory({"groq": OPENAI_OK})
        ans, prov, cached = brain.ask("hi", env={"GROQ_API_KEY": "x"}, post=post)
        self.assertEqual((ans, prov, cached), ("hello from lane", "groq", False))

    def test_429_falls_through_to_gemini(self):
        err = urllib.error.HTTPError("u", 429, "rate", None, None)
        gem = {"candidates": [{"content": {"parts": [{"text": "gemini answer"}]}}]}
        post = fake_post_factory({"groq": err, "generativelanguage": gem})
        ans, prov, _ = brain.ask("hi", env={"GROQ_API_KEY": "x", "GEMINI_API_KEY": "y"}, post=post)
        self.assertEqual((ans, prov), ("gemini answer", "gemini"))

    def test_cohere_shape(self):
        coh = {"message": {"content": [{"type": "text", "text": "cohere answer"}]}}
        post = fake_post_factory({"cohere": coh})
        ans, prov, _ = brain.ask("hi", env={"COHERE_API_KEY": "x"}, post=post)
        self.assertEqual((ans, prov), ("cohere answer", "cohere"))

    def test_no_keys_honest_error(self):
        with self.assertRaises(RuntimeError):
            brain.ask("hi", env={}, post=fake_post_factory({}))

    def test_empty_and_long_question(self):
        with self.assertRaises(ValueError):
            brain.ask("  ", env={})
        with self.assertRaises(ValueError):
            brain.ask("x" * 2001, env={})

    def test_cache_hit_skips_provider(self):
        cache = brain.AnswerCache()
        post = fake_post_factory({"groq": OPENAI_OK})
        brain.ask("same?", env={"GROQ_API_KEY": "x"}, post=post, cache=cache)
        ans, prov, cached = brain.ask("same?", env={"GROQ_API_KEY": "x"}, post=post, cache=cache)
        self.assertTrue(cached)
        self.assertEqual(len(post.calls), 1)

    def test_rate_limiter(self):
        rl = brain.RateLimiter(limit=2, window=60)
        self.assertTrue(rl.allow("a", now=100))
        self.assertTrue(rl.allow("a", now=101))
        self.assertFalse(rl.allow("a", now=102))
        self.assertTrue(rl.allow("a", now=200))

    def test_device_token(self):
        os.environ["JARVIS_DEVICE_TOKEN"] = "test-token"
        try:
            self.assertTrue(brain.device_token_ok("Bearer test-token"))
            self.assertFalse(brain.device_token_ok("Bearer wrong"))
            self.assertFalse(brain.device_token_ok(None))
        finally:
            del os.environ["JARVIS_DEVICE_TOKEN"]
        self.assertTrue(brain.device_token_ok(None))  # unconfigured = open read

    def test_status_data_honest(self):
        self.assertIn("Global Groupware", str(brain.DEADLINES))
        self.assertNotIn("784", str(brain.GITHUB_STATUS))


if __name__ == "__main__":
    unittest.main(verbosity=2)
