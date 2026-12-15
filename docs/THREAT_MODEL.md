# Threat Model & Security Controls

> Security architecture covering the static Vercel portfolio (`index.html`, `projects.html`, `demo.html`), 25 standalone Python modules under `projects/`, and CI/CD policy enforcement (`.github/workflows/ci.yml`). See also [SECURITY.md](../SECURITY.md), [ADR-002](adr/002-strict-csp-static-workbench.md), and [ADR-003](adr/003-windows-sandbox-and-resilience-boundaries.md).

---

## 1. Protected Assets

- **Static Web Surface:** `index.html`, `projects.html`, `demo.html` (8-Lab Live Workbench), `assets/css/styles.css`, `assets/js/{data,main,playgrounds}.js`, `manifest.json`, `resume.pdf`, and certificate images.
- **Python Engineering Modules:** 25 standalone modules in `projects/` (including `appsec-policy-gate`, `appsec-scanner`, `webhook-gateway`, `notes-api`, `agent-dag-runner`, `circuit-breaker`, `rate-limiter`).
- **Build & CI Integrity:** `vercel.json`, `.github/workflows/ci.yml`, `scripts/build_resume.py`, `scripts/run_benchmarks.py`, and developer workspace hygiene (`.gitignore`).

---

## 2. Trust Boundaries

1. **Browser <-> Vercel Edge Static Assets:** Untrusted browser clients fetch static HTML/CSS/JS/PDF over HTTPS; no backend sessions, cookies, or databases exist.
2. **8-Lab Client Workbench (`demo.html`) <-> User-Editable Inputs:** Users paste arbitrary text into Lab 1 (RAG corpus), Lab 5 (password/headers), and Lab 7 (resume/JD), all processed strictly in client memory.
3. **Python CLI / Microservices <-> Local Inputs & Network Requests:** Modules accept local files, JSON payloads, or signed webhook events (`notes-api/app.py`, `webhook-gateway/gateway.py`, `excel-cleaner/clean.py`).
4. **Repository Commits <-> CI Policy Gate:** Pull requests and pushes to `main` execute `pytest`, static config/hygiene checks, and `projects/appsec-policy-gate/scanner.py`.

---

## 3. Threat Matrix & Implemented Controls

| Threat | Attack Vector / Risk | Implemented Control & Verified Evidence |
|---|---|---|
| **Cross-Site Scripting (XSS)** | Malicious markup pasted into 8-lab inputs (`demo.html`) or catalog rendering | Strict CSP in [`vercel.json`](../vercel.json): `script-src 'self'; style-src 'self'; object-src 'none'` (zero `'unsafe-inline'` or `'unsafe-eval'`). [`assets/js/main.js`](../assets/js/main.js) and [`assets/js/playgrounds.js`](../assets/js/playgrounds.js) use `document.createElement()` + `textContent` and `createElementNS()` with zero `innerHTML`, `outerHTML`, `eval()`, or `document.write`. |
| **URL & SVG Data-URI Injection** | `javascript:` / protocol-relative `//` links or unsanitized SVG attributes | `safeUrl(raw, allowSvgData)` in `assets/js/main.js` permits only `https:`, `http:`, `mailto:`, `tel:`, and relative paths; `data:image/svg+xml` is gated behind `allowSvgData` with `escapeSvgText()` escaping `&`, `<`, `>`, `"`. |
| **Clickjacking, MIME Sniffing & Sensor Abuse** | Framing portfolio inside malicious `<iframe>` or abusing browser APIs | [`vercel.json`](../vercel.json) enforces `X-Frame-Options: DENY`, `frame-ancestors 'none'`, `X-Content-Type-Options: nosniff`, `Strict-Transport-Security: max-age=63072000; includeSubDomains; preload`, `Referrer-Policy: strict-origin-when-cross-origin`, and `Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), usb=()`. |
| **Unsafe Python Sinks & Weak Crypto** | `eval`/`exec`, `shell=True`, unsafe `pickle`/`yaml.load`, MD5/SHA1, dynamic SQL | [`projects/appsec-policy-gate/scanner.py`](../projects/appsec-policy-gate/scanner.py) (`scan_python_ast()`) enforces rules `SEC001`–`SEC005`, emits SARIF v2.1.0 (`to_sarif()`), and audits HTTP headers (`HDR001`–`HDR006`). Runs on `projects/` in `.github/workflows/ci.yml`. |
| **Credential / Secret Leakage** | Accidental commit of API keys, tokens, private keys, or `.env` files | Zero backend secrets required. `.gitignore` excludes `.env*`. `scan_secrets()` detects `SECRET001`–`SECRET004` (`AKIA...`, `ghp_...`, `PRIVATE KEY`, credential assignments) and `SECRET005` (`shannon_entropy >= 4.0` on 20+ char literals), redacting matches via `_redact_secret()` (`****`). |
| **Webhook Forgery, Replay & Privilege Escalation** | Replayed delivery IDs, stale timestamps, timing side-channels, unauthorized actions | [`projects/webhook-gateway/gateway.py`](../projects/webhook-gateway/gateway.py) enforces `hmac.compare_digest` over `f"{timestamp}.{body}"`, a `300s` freshness window, bounded `ReplayCache` (`max_entries=10000`), log-safe reasons (`ok`, `stale_timestamp`, `bad_signature`, `replay`), and `ROLES` RBAC (`viewer`, `operator`, `admin`). |
| **Burst Abuse & Payload DoS** | Unbounded POST bodies, concurrency storms, or downstream cascading hangs | [`projects/notes-api/app.py`](../projects/notes-api/app.py) rejects `Content-Length < 0` or `> 1_048_576` bytes (`400`). [`projects/rate-limiter/limiter.py`](../projects/rate-limiter/limiter.py) (`TokenBucket`, `SlidingWindowLog`, `LeakyBucket`, `TenantLimiterStore`), [`projects/circuit-breaker/breaker.py`](../projects/circuit-breaker/breaker.py), and [`projects/agent-dag-runner/dag_runner.py`](../projects/agent-dag-runner/dag_runner.py) (`max_concurrency`, `timeout`) enforce explicit bounds. |

---

## 4. Solo Founder Launch Checklist

Run these checks before every production deploy or release tag:

1. **Environment & Secrets Hygiene:** Verify zero `.env*` files are tracked (`git status`) and run `python projects/appsec-policy-gate/scanner.py projects/ --fail-on high` (expected: `0` high findings, `passed: true`).
2. **Automated Test & Warning Gate:** Run `python -W error -m pytest tests projects/ai-resume-analyzer/test_analyze.py -v` (expected: `74 passed`).
3. **Deterministic Benchmarks & Resume Check:** Run `python scripts/run_benchmarks.py` (`8` benchmarks pass) and `python scripts/build_resume.py --check` (`1` page, `12` clickable links, `status: ok`).
4. **CSP & Asset Smoke Test:** Serve locally via `python -m http.server 8000` and verify `index.html`, `projects.html`, `demo.html` (all 8 lab tabs `#rag`..`#attention`), and `resume.pdf` load with zero console/CSP errors.
5. **Backups & Rollback Readiness:** Tag release commits in Git before deploying to Vercel so static edge deployments and `resume.pdf` can be rolled back atomically.
6. **User & Recruiter Onboarding:** Confirm top-fold links in `index.html`, `README.md`, and `resume.pdf` resolve to live `https://kanthi-kiran.vercel.app` routes and up-to-date internship availability (July 2026 – July 2027).
