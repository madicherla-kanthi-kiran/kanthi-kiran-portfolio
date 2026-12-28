"""Kanthi Kiran portfolio API.

The root path is for people opening the backend link in a browser.
Machine-readable health checks live at /health and /api/status.
"""

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from urllib.parse import urlparse

try:
    import brain
except ImportError:  # when run as backend.app
    from backend import brain

_cache = brain.AnswerCache()
_limiter = brain.RateLimiter(limit=20, window=60)

SERVICE = "kanthi-kiran-api"
PORTFOLIO = "https://kanthi-kiran.vercel.app"

HOME_PAGE = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Kanthi Kiran API — Working</title>
<meta name="description" content="Backend service for Kanthi Kiran's portfolio.">
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin:0; min-height:100vh; display:grid; place-items:center; padding:24px;
    font-family: Inter, system-ui, -apple-system, "Segoe UI", sans-serif;
    background: radial-gradient(900px 500px at 20% 0%, #1d2a52 0%, transparent 60%),
                radial-gradient(800px 500px at 100% 100%, #12332e 0%, transparent 55%), #070b16;
    color:#eef2ff; }}
  main {{ width:min(640px,100%); padding:40px; border:1px solid rgba(255,255,255,.14);
    border-radius:24px; background:rgba(255,255,255,.06); backdrop-filter: blur(14px);
    box-shadow:0 24px 70px rgba(0,0,0,.45); }}
  .badge {{ display:inline-flex; align-items:center; gap:8px; padding:7px 12px; border-radius:999px;
    background:rgba(52,211,153,.14); color:#6ee7b7; font-size:14px; font-weight:650; }}
  .dot {{ width:9px; height:9px; border-radius:50%; background:#34d399; box-shadow:0 0 0 5px rgba(52,211,153,.18); }}
  h1 {{ margin:22px 0 10px; font-size:clamp(32px,6vw,48px); line-height:1.05; letter-spacing:-.03em; }}
  p {{ margin:0; color:#b9c4df; font-size:17px; line-height:1.65; }}
  .links {{ display:flex; flex-wrap:wrap; gap:12px; margin-top:30px; }}
  a {{ padding:12px 18px; border-radius:12px; text-decoration:none; font-weight:700; }}
  a.primary {{ background:#eef2ff; color:#0a1020; }}
  a.secondary {{ color:#eef2ff; border:1px solid rgba(255,255,255,.22); }}
  code {{ color:#a5b4fc; }}
  footer {{ margin-top:28px; color:#8492b3; font-size:14px; }}
</style>
</head>
<body>
<main>
  <span class="badge"><span class="dot"></span> Backend working</span>
  <h1>Kanthi Kiran API</h1>
  <p>This is the backend service for my portfolio. It is online and responding normally.
     The main website is on Vercel — open it below.</p>
  <div class="links">
    <a class="primary" href="{PORTFOLIO}">Open portfolio</a>
    <a class="secondary" href="{PORTFOLIO}/projects.html">View projects</a>
    <a class="secondary" href="{PORTFOLIO}/resume.pdf">Resume</a>
    <a class="secondary" href="/docs">API docs</a>
    <a class="secondary" href="/health">Health check</a>
  </div>
  <footer>Service <code>{SERVICE}</code> · Status <code>ok</code></footer>
</main>
</body>
</html>
""".encode("utf-8")

ENDPOINTS = [
    ("GET", "/health", "Service health check"),
    ("GET", "/api", "API index (this list as JSON)"),
    ("GET", "/api/profile", "Name, role, focus areas and education"),
    ("GET", "/api/projects", "Featured projects"),
    ("GET", "/api/skills", "Core skills"),
    ("GET", "/api/links", "Portfolio, projects, demo, resume, GitHub, LinkedIn"),
    ("GET", "/api/status", "Service + provider configured booleans (no keys)"),
    ("POST", "/api/search", "Jarvis web search via Tavily env key: {query} -> {results} (device token)"),
    ("GET", "/api/embeddings/status", "Jina embeddings configured status"),
    ("GET", "/api/deadlines", "Jarvis deadlines snapshot (device token if configured)"),
    ("GET", "/api/jobs/status", "Jarvis job-search status"),
    ("GET", "/api/github/status", "Jarvis GitHub/portfolio status"),
    ("POST", "/api/ask", "Jarvis brain: {question} -> {answer, provider} (device token)"),
    ("POST", "/api/translate", "Jarvis translate: {text, target} -> {translation} (device token)"),
    ("POST", "/api/drive/backup", "Jarvis drive: save notes/history backup (device token)"),
    ("GET", "/api/drive/backup", "Jarvis drive: load backup (device token, server-memory copy)"),
]

_rows = "".join(
    f'<tr><td><code>{m}</code></td><td><a href="{path}"><code>{path}</code></a></td><td>{desc}</td></tr>'
    for m, path, desc in ENDPOINTS
)
DOCS_PAGE = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Kanthi Kiran API — Docs</title>
<style>
 body{{margin:0;padding:32px 20px;font-family:Inter,system-ui,sans-serif;background:#070b16;color:#eef2ff}}
 main{{max-width:820px;margin:auto}} h1{{letter-spacing:-.03em}} p{{color:#b9c4df;line-height:1.6}}
 table{{width:100%;border-collapse:collapse;margin-top:24px;background:rgba(255,255,255,.05);border-radius:16px;overflow:hidden}}
 td{{padding:14px 16px;border-bottom:1px solid rgba(255,255,255,.09);vertical-align:top}}
 code{{color:#a5b4fc}} a{{color:#eef2ff}} .back{{display:inline-block;margin-top:24px}}
</style></head><body><main>
<h1>API Docs</h1>
<p>Public read-only JSON endpoints for Kanthi Kiran's portfolio backend. Click any path to try it live. No key needed.</p>
<table>{_rows}</table>
<a class="back" href="/">← Back to backend home</a> &nbsp;·&nbsp; <a href="{PORTFOLIO}">Open portfolio</a>
</main></body></html>
""".encode("utf-8")


class Handler(BaseHTTPRequestHandler):
    server_version = "KanthiKiranAPI/1.0"

    def _send(self, status, body, content_type, head_only=False):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        if not head_only:
            self.wfile.write(body)

    def _handle(self, head_only=False):
        path = urlparse(self.path).path.rstrip("/") or "/"
        if path == "/":
            self._send(200, HOME_PAGE, "text/html; charset=utf-8", head_only)
        elif path == "/health":
            body = json.dumps({"status": "ok", "service": SERVICE}).encode()
            self._send(200, body, "application/json", head_only)
        elif path == "/api/status":
            body = json.dumps(brain.status()).encode()
            self._send(200, body, "application/json", head_only)
        elif path == "/api":
            body = json.dumps({"service": SERVICE, "docs": "/docs",
                "endpoints": [{"method": m, "path": pth, "description": d} for m, pth, d in ENDPOINTS]}).encode()
            self._send(200, body, "application/json", head_only)
        elif path in ("/docs", "/api/docs"):
            self._send(200, DOCS_PAGE, "text/html; charset=utf-8", head_only)
        elif path == "/api/links":
            body = json.dumps({"portfolio": PORTFOLIO, "projects": PORTFOLIO + "/projects.html", "demo": PORTFOLIO + "/demo.html", "resume": PORTFOLIO + "/resume.pdf", "github": "https://github.com/madicherla-kanthi-kiran", "linkedin": "https://www.linkedin.com/in/kanthi-kiran-04a02b25a"}).encode()
            self._send(200, body, "application/json", head_only)
        elif path == "/api/profile":
            body = json.dumps({"name": "Madicherla Kanthi Kiran", "role": "AI/ML Engineer", "focus": ["Quantum Computing", "Computer Vision", "GenAI"], "education": "VIT-AP M.Tech CSE 2027", "portfolio": PORTFOLIO}).encode()
            self._send(200, body, "application/json", head_only)
        elif path == "/api/projects":
            body = json.dumps({"projects": ["Vector Index", "MLOps Drift Gate", "Webhook Gateway", "Quantum Noise Lab", "Telemetry Anomaly", "Circuit Breaker"]}).encode()
            self._send(200, body, "application/json", head_only)
        elif path == "/api/deadlines":
            if not brain.device_token_ok(self.headers.get("Authorization")):
                self._send(401, json.dumps({"error": "device token required"}).encode(), "application/json", head_only)
            else:
                self._send(200, json.dumps(brain.DEADLINES).encode(), "application/json", head_only)
        elif path in ("/api/jobs", "/api/jobs/status"):
            if not brain.device_token_ok(self.headers.get("Authorization")):
                self._send(401, json.dumps({"error": "device token required"}).encode(), "application/json", head_only)
            else:
                self._send(200, json.dumps(brain.JOBS_STATUS).encode(), "application/json", head_only)
        elif path in ("/api/github", "/api/github/status"):
            if not brain.device_token_ok(self.headers.get("Authorization")):
                self._send(401, json.dumps({"error": "device token required"}).encode(), "application/json", head_only)
            else:
                self._send(200, json.dumps(brain.GITHUB_STATUS).encode(), "application/json", head_only)
        elif path == "/api/drive/backup":
            if not brain.drive_token_ok(self.headers.get("Authorization")):
                self._send(401, json.dumps({"error": "device token required"}).encode(), "application/json", head_only)
            else:
                saved = brain.drive_load()
                if saved is None:
                    self._send(404, json.dumps({"error": "no backup saved since server restart"}).encode(), "application/json", head_only)
                else:
                    self._send(200, json.dumps(saved).encode(), "application/json", head_only)
        elif path == "/api/embeddings/status":
            self._send(200, json.dumps(brain.embeddings_status()).encode(), "application/json", head_only)
        elif path == "/api/skills":
            body = json.dumps({"skills": ["Python", "Machine Learning", "Quantum Computing", "Computer Vision", "GenAI", "React", "Node.js"]}).encode()
            self._send(200, body, "application/json", head_only)
        else:
            body = json.dumps(
                {"status": "not_found", "service": SERVICE, "health": "/health"}
            ).encode()
            self._send(404, body, "application/json", head_only)

    def do_GET(self):
        self._handle()

    def do_POST(self):
        path = urlparse(self.path).path.rstrip("/") or "/"
        if path in ("/api/translate", "/api/drive/backup", "/api/search"):
            self._handle_v3_post(path)
            return
        if path != "/api/ask":
            self._send(404, json.dumps({"status": "not_found"}).encode(), "application/json")
            return
        if brain.ask_requires_token() and not brain.device_token_ok(self.headers.get("Authorization")):
            self._send(401, json.dumps({"error": "device token required"}).encode(), "application/json")
            return
        client = self.headers.get("Authorization", "")[-8:] or self.client_address[0]
        if not _limiter.allow(client):
            self._send(429, json.dumps({"error": "rate limited, try again in a minute"}).encode(), "application/json")
            return
        try:
            length = min(int(self.headers.get("Content-Length", "0")), 8192)
            payload = json.loads(self.rfile.read(length) or b"{}")
            answer, provider, cached = brain.ask(str(payload.get("question", "")), cache=_cache)
            self._send(200, json.dumps({"answer": answer, "provider": provider, "cached": cached}).encode(), "application/json")
        except ValueError as e:
            self._send(400, json.dumps({"error": str(e)}).encode(), "application/json")
        except RuntimeError as e:
            self._send(503, json.dumps({"error": str(e)}).encode(), "application/json")
        except Exception:
            self._send(400, json.dumps({"error": "bad request"}).encode(), "application/json")

    def _handle_v3_post(self, path):
        if path == "/api/search":
            if brain.ask_requires_token() and not brain.device_token_ok(self.headers.get("Authorization")):
                self._send(401, json.dumps({"error": "device token required"}).encode(), "application/json")
                return
        elif not brain.drive_token_ok(self.headers.get("Authorization")):
            self._send(401, json.dumps({"error": "device token required"}).encode(), "application/json")
            return
        client = self.headers.get("Authorization", "")[-8:] or self.client_address[0]
        if not _limiter.allow(client):
            self._send(429, json.dumps({"error": "rate limited, try again in a minute"}).encode(), "application/json")
            return
        try:
            length = min(int(self.headers.get("Content-Length", "0")), 131072)
            payload = json.loads(self.rfile.read(length) or b"{}")
            if path == "/api/drive/backup":
                saved = brain.drive_save(payload)
                self._send(200, json.dumps({"saved": True, "saved_at": saved["saved_at"],
                    "note": "server-memory copy; lost on restart. Local export is durable."}).encode(),
                    "application/json")
            elif path == "/api/search":
                self._send(200, json.dumps(brain.search(
                    str(payload.get("query", "")), max_results=payload.get("max_results", 5))).encode(),
                    "application/json")
            else:
                translation, provider = brain.translate(
                    str(payload.get("text", "")), str(payload.get("target", "")))
                self._send(200, json.dumps({"translation": translation,
                    "provider": provider}).encode(), "application/json")
        except ValueError as e:
            self._send(400, json.dumps({"error": str(e)}).encode(), "application/json")
        except RuntimeError as e:
            self._send(503, json.dumps({"error": str(e)}).encode(), "application/json")
        except Exception:
            self._send(400, json.dumps({"error": "bad request"}).encode(), "application/json")

    def do_HEAD(self):
        self._handle(head_only=True)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()
