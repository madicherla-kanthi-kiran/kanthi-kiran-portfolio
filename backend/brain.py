"""Kiran Jarvis backend brain: provider routing, cache, rate limit, auth.

Stdlib only. Provider keys come ONLY from environment variables on the
server (Render env). No key is ever in the APK, this repo, or a response.
Providers, in order: Groq -> Gemini -> Z.ai -> Cohere -> OpenRouter.
A provider with no env key is skipped. 429 stops that provider for the
rest of the request and falls through to the next lane.
"""
import hashlib
import hmac
import json
import os
import time
import urllib.error
import urllib.request

SYSTEM_PROMPT = (
    "You are Kiran, a helpful assistant for Madicherla Kanthi Kiran, "
    "a VIT-AP M.Tech Integrated CSE student (2022-2027) focused on AI/ML, "
    "GenAI and quantum computing. Answer briefly and truthfully. Never invent "
    "experience, metrics or credentials. Never provide answers to a live "
    "assessment, interview test or exam in progress; offer preparation help "
    "instead. If unsure, say so."
)

# name -> (env key, model env, default model, kind, url)
PROVIDERS = [
    ("groq", "GROQ_API_KEY", "GROQ_MODEL", "openai/gpt-oss-20b", "openai",
     "https://api.groq.com/openai/v1/chat/completions"),
    ("gemini", "GEMINI_API_KEY", "GEMINI_MODEL", "gemini-3.5-flash-lite", "gemini",
     "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"),
    ("zai", "ZAI_API_KEY", "ZAI_MODEL", "glm-4.7-flash", "openai",
     "https://api.z.ai/api/paas/v4/chat/completions"),
    ("cohere", "COHERE_API_KEY", "COHERE_MODEL", "command-a-03-2025", "cohere",
     "https://api.cohere.com/v2/chat"),
    ("openrouter", "OPENROUTER_API_KEY", "OPENROUTER_MODEL", "openrouter/free", "openai",
     "https://openrouter.ai/api/v1/chat/completions"),
]

DEADLINES = {
    "updated": "2026-12-27",
    "note": "Local snapshot. View only; no alarm is set by the app.",
    "items": [
        {"when": "2026-12-28 09:49 IST", "title": "Global Groupware — Software Testing assessment (10 min, camera/mic)"},
        {"when": "2026-12-28 09:50 IST", "title": "Dhawale — Mobile App assessment (10 min, camera/mic)"},
        {"when": "2026-12-28 18:42 IST", "title": "Save8 AI interview soft target (~30 min, Flowmingo)"},
        {"when": "2026-12-30", "title": "Dell Buildathon concept note (team, register both links)"},
        {"when": "2027-01-24 23:59 IST", "title": "Novartis NEST 3.0 team lock"},
        {"when": "2027-01-31", "title": "Novartis NEST 3.0 Round 1 five-slide abstract"},
    ],
    "order": "Global first, Dhawale second, Save8 evening.",
}

JOBS_STATUS = {
    "updated": "2026-12-27",
    "summary": "Job search active: South India first (Hyderabad/Chennai/Bengaluru), "
               "eligible 2027 intern/graduate roles only. Counts are reconciled "
               "in the tracker before reporting; this endpoint does not invent totals.",
    "next": ["Global Groupware assessment 28 Dec 09:49 IST",
             "Dhawale assessment 28 Dec 09:50 IST",
             "Save8 interview soft target 28 Dec 18:42 IST"],
    "links": {"linkedin": "https://www.linkedin.com/jobs/",
              "internshala": "https://internshala.com/internships/",
              "naukri": "https://www.naukri.com/",
              "wellfound": "https://wellfound.com/jobs"},
}

GITHUB_STATUS = {
    "updated": "2026-12-27",
    "profile": "https://github.com/madicherla-kanthi-kiran",
    "portfolio": "https://kanthi-kiran.vercel.app",
    "summary": "Quantum + AI portfolio. Public test totals are recounted across "
               "all repos before quoting; no stale total is served here.",
}


def device_token_ok(header_value):
    """True if no token configured (open read) or bearer matches env token."""
    expected = os.environ.get("JARVIS_DEVICE_TOKEN", "")
    if not expected:
        return True
    supplied = ""
    if header_value and header_value.startswith("Bearer "):
        supplied = header_value[7:].strip()
    return bool(supplied) and hmac.compare_digest(supplied, expected)


def ask_requires_token():
    return bool(os.environ.get("JARVIS_DEVICE_TOKEN", ""))


class RateLimiter:
    def __init__(self, limit=20, window=60):
        self.limit, self.window, self.hits = limit, window, {}

    def allow(self, key, now=None):
        now = time.time() if now is None else now
        bucket = [t for t in self.hits.get(key, []) if now - t < self.window]
        if len(bucket) >= self.limit:
            self.hits[key] = bucket
            return False
        bucket.append(now)
        self.hits[key] = bucket
        return True


class AnswerCache:
    def __init__(self, ttl=3600, max_items=128):
        self.ttl, self.max_items, self.store = ttl, max_items, {}

    @staticmethod
    def key(question):
        return hashlib.sha256(question.strip().lower().encode()).hexdigest()

    def get(self, question, now=None):
        now = time.time() if now is None else now
        item = self.store.get(self.key(question))
        if item and now - item[0] < self.ttl:
            return item[1]
        return None

    def put(self, question, answer, now=None):
        now = time.time() if now is None else now
        if len(self.store) >= self.max_items:
            self.store.pop(next(iter(self.store)))
        self.store[self.key(question)] = (now, answer)


def _post_json(url, payload, headers, timeout=20):
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode(), method="POST",
        headers={"Content-Type": "application/json",
                 "User-Agent": "kanthi-kiran-api/2.0", **headers})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode())


def call_provider(name, key, model, kind, url, question, post=_post_json):
    if kind == "openai":
        data = post(url, {"model": model, "max_tokens": 512, "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": question}]},
            {"Authorization": "Bearer " + key})
        return data["choices"][0]["message"]["content"].strip()
    if kind == "gemini":
        data = post(url.format(model=model),
                    {"systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
                     "contents": [{"parts": [{"text": question}]}]},
                    {"x-goog-api-key": key})
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()
    if kind == "cohere":
        data = post(url, {"model": model, "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": question}]},
            {"Authorization": "Bearer " + key})
        parts = data["message"]["content"]
        return "".join(p.get("text", "") for p in parts).strip()
    raise ValueError("unknown provider kind " + kind)


def ask(question, env=None, post=_post_json, cache=None):
    """Return (answer, provider, cached). Raises RuntimeError if no lane works."""
    env = os.environ if env is None else env
    question = (question or "").strip()
    if not question:
        raise ValueError("question is empty")
    if len(question) > 2000:
        raise ValueError("question too long (max 2000 chars)")
    if cache is not None:
        hit = cache.get(question)
        if hit:
            return hit, "cache", True
    errors = []
    for name, key_env, model_env, default_model, kind, url in PROVIDERS:
        key = env.get(key_env, "")
        if not key:
            continue
        model = env.get(model_env, default_model)
        try:
            answer = call_provider(name, key, model, kind, url, question, post=post)
            if answer:
                if cache is not None:
                    cache.put(question, answer)
                return answer, name, False
            errors.append(name + ": empty")
        except urllib.error.HTTPError as e:
            errors.append("%s: HTTP %s" % (name, e.code))  # 429 -> next lane, no retry
        except Exception as e:  # network/parse: next lane, never leak key/detail
            errors.append("%s: %s" % (name, type(e).__name__))
    if not errors:
        raise RuntimeError("no provider key configured on server")
    raise RuntimeError("all providers failed: " + "; ".join(errors))


# ---- Jarvis v3: cloud drive backup + translate ---------------------------
# Drive backup is ONE slot in server memory (Render free tier: lost on
# restart/redeploy). It is a convenience copy, NOT durable storage; the app
# also offers local JSON export/import which is the durable copy. Access
# requires JARVIS_DEVICE_TOKEN to be configured AND matched -- unlike the
# read-only status endpoints, an unconfigured token never opens the drive.

DRIVE_MAX_BYTES = 65536
DRIVE_FIELDS = ("notes", "history", "favourites")
_drive_store = {}


def drive_token_ok(header_value):
    """Strict: token must be configured on the server and match exactly."""
    expected = os.environ.get("JARVIS_DEVICE_TOKEN", "")
    if not expected:
        return False
    supplied = ""
    if header_value and header_value.startswith("Bearer "):
        supplied = header_value[7:].strip()
    return bool(supplied) and hmac.compare_digest(supplied, expected)


def drive_save(payload):
    """Validate + store backup dict. Returns stored dict. ValueError if bad."""
    if not isinstance(payload, dict):
        raise ValueError("backup must be a JSON object")
    clean = {}
    for field in DRIVE_FIELDS:
        value = payload.get(field, "")
        if not isinstance(value, str):
            raise ValueError(field + " must be text")
        clean[field] = value
    if len(json.dumps(clean).encode()) > DRIVE_MAX_BYTES:
        raise ValueError("backup too large (max 64 KB)")
    clean["saved_at"] = int(time.time())
    _drive_store.clear()
    _drive_store.update(clean)
    return dict(clean)


def drive_load():
    """Return stored backup dict, or None if nothing saved since restart."""
    return dict(_drive_store) if _drive_store else None


TRANSLATE_TARGETS = {"hi": "Hindi", "te": "Telugu", "en": "English",
                     "hindi": "Hindi", "telugu": "Telugu", "english": "English"}


def translate(text, target, env=None, post=_post_json):
    """Translate via the same provider lanes as ask(). Honest RuntimeError
    when no provider key is configured (app then tries its free fallback)."""
    text = (text or "").strip()
    if not text:
        raise ValueError("text is empty")
    if len(text) > 1000:
        raise ValueError("text too long (max 1000 chars)")
    lang = TRANSLATE_TARGETS.get((target or "").strip().lower())
    if not lang:
        raise ValueError("target must be hindi, telugu or english")
    prompt = ("Translate the following text to %s. Reply with ONLY the "
              "translation, no explanation:\n\n%s" % (lang, text))
    answer, provider, _ = ask(prompt, env=env, post=post, cache=None)
    return answer, provider


# ---- Jarvis v6: status aggregation + Tavily search + Jina embeddings ----
# Booleans only: whether each env key is configured. Values never leave server.
EXTRA_LANES = [
    ("tavily", "TAVILY_API_KEY", "web search"),
    ("jina", "JINA_API_KEY", "embeddings (jina-embeddings-v3)"),
    ("huggingface", "HUGGINGFACE_API_KEY", "models (whoami verified in vault)"),
]

def status(env=None):
    env = os.environ if env is None else env
    providers = {}
    for name, key_env, model_env, default_model, kind, url in PROVIDERS:
        providers[name] = {"configured": bool(env.get(key_env, "")),
                           "model": env.get(model_env, default_model), "kind": "chat"}
    for name, key_env, kind in EXTRA_LANES:
        providers[name] = {"configured": bool(env.get(key_env, "")), "kind": kind}
    return {
        "status": "ok", "service": "kanthi-kiran-api",
        "device_token_configured": bool(env.get("JARVIS_DEVICE_TOKEN", "")),
        "providers": providers,
        "chat_ready": any(providers[n]["configured"] for n, *_ in PROVIDERS),
        "search_ready": providers["tavily"]["configured"],
        "embeddings_ready": providers["jina"]["configured"],
        "endpoints": ["/health", "/api/status", "/api/deadlines", "/api/jobs/status",
                      "/api/github/status", "/api/ask", "/api/translate",
                      "/api/search", "/api/drive/backup"],
        "note": "configured = env key present on server. Keys are never returned.",
    }

def search(query, env=None, post=_post_json, max_results=5):
    """Tavily web search via TAVILY_API_KEY env. Honest error if unset."""
    env = os.environ if env is None else env
    query = (query or "").strip()
    if not query:
        raise ValueError("query is empty")
    if len(query) > 400:
        raise ValueError("query too long (max 400 chars)")
    key = env.get("TAVILY_API_KEY", "")
    if not key:
        raise RuntimeError("tavily not configured on server (TAVILY_API_KEY)")
    try:
        data = post("https://api.tavily.com/search",
                    {"query": query, "max_results": max(1, min(int(max_results), 10)),
                     "search_depth": "basic"},
                    {"Authorization": "Bearer " + key})
    except urllib.error.HTTPError as e:
        raise RuntimeError("tavily HTTP %s" % e.code)
    results = [{"title": r.get("title", ""), "url": r.get("url", ""),
                "snippet": (r.get("content", "") or "")[:300]}
               for r in data.get("results", [])]
    return {"query": query, "results": results, "provider": "tavily"}

def embeddings_status(env=None):
    env = os.environ if env is None else env
    return {"provider": "jina", "model": env.get("JINA_MODEL", "jina-embeddings-v3"),
            "configured": bool(env.get("JINA_API_KEY", "")), "dimensions": 1024,
            "note": "status only; embedding calls run server-side when configured"}
