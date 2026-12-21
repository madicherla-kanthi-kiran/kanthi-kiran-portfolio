# Free deployment: portfolio (static site)

This is a plain static site (HTML/CSS/JS, no build step), so every free
static host fits. **Vercel is the current live host**; the other configs are
ready-made fallbacks, not parallel live deployments.

## What is configured

| File | Host | Status |
| --- | --- | --- |
| `vercel.json` | Vercel | Active config: security headers, no build |
| `.vercelignore` | Vercel | Keeps working files (`deploy.py`, backups, docs) unpublished |
| `netlify.toml` | Netlify | Fallback: same headers, publish `.` |
| `_headers` | Netlify / Cloudflare Pages | Header file those hosts read natively |
| `.assetsignore` | Cloudflare Pages | Publish exclusions |
| `deploy/examples/*` | Render static, Cloudflare Pages, Docker/nginx | Examples only |
| `scripts/health_check.py` | any | Probes a URL, exit 0 = healthy |
| `.github/workflows/ci.yml` | GitHub Actions | Parses configs, serves the site, health-checks pages |

## Known gaps to fix before relying on the fallbacks

1. ~~`_headers` blocks the microphone~~ — fixed: `_headers` now uses
   `microphone=(self)`, matching `vercel.json`/`netlify.toml`, so
   `voice.html` works on Netlify/Cloudflare Pages fallbacks.
2. **`deploy.py` uploads an explicit file list** and generates its own
   `vercel.json`. New files (including this doc and the configs above) are
   not published by that script, and header changes must be made in both
   places until deployment switches to Vercel's Git integration.
3. **`resume.pdf` canonical copy** lives in this folder (`resume.pdf`,
   15,001 bytes, sha256 `50ca2b34…`, Dec-19 fixed one-page version) and
   `deploy.py` uploads it from here. The GitHub repo root also contains a
   `resume.pdf`, but that copy is the older 15,018-byte pre-fix layout —
   replace only that single binary file in the repo; never sync either
   whole local folder over the hybrid GitHub repo. Until that single-file
   replacement lands, a Git-only deploy serves the stale layout, while the
   live Vercel deploy serves the fixed one.
4. Netlify/Render publishing `.` serves everything in the root that is not
   ignored. Keep private files out of the root.

## Local check

```bash
python -m http.server 8000 --bind 127.0.0.1
python scripts/health_check.py --url http://127.0.0.1:8000/
python scripts/health_check.py --url https://<deployed-host>/ --retries 5
```

## Docker check

No root `Dockerfile`: a static host serves this better and free.
`deploy/examples/Dockerfile.static.example` covers self-hosting if needed.

## GitHub Actions

- Existing CI (`.github/workflows/ci.yml`) already runs the test suite on push
  and pull request with read-only permissions. Deployment is deliberately
  **not** automatic: a green test run should not silently publish anything.
- `deploy/examples/github-actions-deploy.yml.example` is a manual
  (`workflow_dispatch`) skeleton: it runs tests, then probes the deployed URL
  with `scripts/health_check.py`. Copy it to `.github/workflows/deploy.yml`
  only after the hosting account exists.
- Provider tokens, if ever needed, go in GitHub **Actions secrets**
  (Settings -> Secrets and variables -> Actions) and are referenced as
  `${{ secrets.NAME }}`. Never commit a token, and never echo one in a step.
- Prefer the host's own Git integration (Vercel/Netlify/Cloudflare Pages/
  Render auto-deploy from the repo) over storing deploy tokens in Actions.

## Truthful free-tier limits (checked December 2026; providers change these)

Free tiers are for demos and personal projects, not production SLAs. Always
re-check the provider's current pricing/limits page before relying on a number.

- **Render (free web service):** spins down after ~15 minutes without inbound
  traffic and takes about a minute to wake; the filesystem is ephemeral (local
  files and in-memory state are lost on spin-down/restart/redeploy); free
  instance hours are capped per workspace per month. Render's own FAQ:
  https://render.com/docs/faq
- **Vercel (Hobby):** free for personal, non-commercial use only; monthly
  transfer/request/function allowances apply and exceeding them pauses the
  feature rather than billing you.
- **Netlify (free):** usage is metered in credits (deploys, bandwidth and
  requests all draw from the same pool); when credits run out, sites pause
  until the next cycle.
- **Cloudflare Pages (free):** static asset requests are free and unmetered;
  limits sit on builds per month, files per site, max file size, and any
  server-side Functions usage.
- **GitHub Actions (free for public repos):** standard runners are free for
  public repositories; private repos have a monthly minutes allowance. Keep
  jobs short, cache where useful, and never print secrets in logs.

No free tier here gives backups, uptime guarantees, or support. Anything that
must survive a restart belongs in a real database/object store, and anything
private needs authentication in front of it first.
