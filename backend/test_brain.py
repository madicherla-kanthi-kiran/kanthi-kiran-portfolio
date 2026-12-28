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

    def test_drive_requires_configured_token(self):
        os.environ.pop("JARVIS_DEVICE_TOKEN", None)
        self.assertFalse(brain.drive_token_ok("Bearer " + "test" + "-token"))  # unconfigured = closed
        self.assertFalse(brain.drive_token_ok(None))
        os.environ["JARVIS_DEVICE_TOKEN"] = "test-token"
        try:
            self.assertTrue(brain.drive_token_ok("Bearer " + "test" + "-token"))
            self.assertFalse(brain.drive_token_ok("Bearer " + "wrong"))
        finally:
            del os.environ["JARVIS_DEVICE_TOKEN"]

    def test_drive_save_load_roundtrip(self):
        brain._drive_store.clear()
        self.assertIsNone(brain.drive_load())
        saved = brain.drive_save({"notes": "buy milk", "history": "open youtube",
                                  "favourites": "weather", "evil": "dropped"})
        self.assertEqual(saved["notes"], "buy milk")
        self.assertNotIn("evil", saved)
        self.assertEqual(brain.drive_load()["history"], "open youtube")
        with self.assertRaises(ValueError):
            brain.drive_save({"notes": 123})
        with self.assertRaises(ValueError):
            brain.drive_save({"notes": "x" * 70000})
        with self.assertRaises(ValueError):
            brain.drive_save("not a dict")
        brain._drive_store.clear()

    def test_translate_via_provider_lane(self):
        post = fake_post_factory({"groq": {"choices": [{"message": {"content": "namaste"}}]}})
        text, prov = brain.translate("hello", "hindi", env={"GROQ_API_KEY": "x"}, post=post)
        self.assertEqual((text, prov), ("namaste", "groq"))
        with self.assertRaises(ValueError):
            brain.translate("hello", "klingon", env={"GROQ_API_KEY": "x"}, post=post)
        with self.assertRaises(RuntimeError):  # no keys = honest 503 upstream
            brain.translate("hello", "te", env={}, post=fake_post_factory({}))

    def test_status_data_honest(self):
        self.assertIn("Global Groupware", str(brain.DEADLINES))
        self.assertNotIn("784", str(brain.GITHUB_STATUS))



class V6Test(unittest.TestCase):
    def test_status_booleans_no_keys(self):
        st = brain.status(env={"GROQ_API_KEY": "secret-x", "TAVILY_API_KEY": "secret-y"})
        self.assertTrue(st["providers"]["groq"]["configured"])
        self.assertFalse(st["providers"]["gemini"]["configured"])
        self.assertTrue(st["chat_ready"] and st["search_ready"])
        self.assertFalse(st["embeddings_ready"])
        self.assertNotIn("secret-x", str(st)); self.assertNotIn("secret-y", str(st))
    def test_search_tavily_shape_and_unset(self):
        post = fake_post_factory({"tavily": {"results": [{"title": "T", "url": "https://e.com", "content": "c"}]}})
        out = brain.search("jobs", env={"TAVILY_API_KEY": "k"}, post=post)
        self.assertEqual(out["results"][0]["url"], "https://e.com")
        with self.assertRaises(RuntimeError):
            brain.search("jobs", env={}, post=post)
        with self.assertRaises(ValueError):
            brain.search(" ", env={"TAVILY_API_KEY": "k"}, post=post)
    def test_embeddings_status(self):
        self.assertFalse(brain.embeddings_status(env={})["configured"])
        self.assertTrue(brain.embeddings_status(env={"JINA_API_KEY": "k"})["configured"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
