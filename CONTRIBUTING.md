# Contributing

Thanks for your interest in contributing to the portfolio and standalone engineering modules.

## Local Setup

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux:        source .venv/bin/activate
pip install -r requirements.txt
```

To preview the static site locally without a backend:

```bash
python -m http.server 8000
```

## Development Rules

1. **Pure-Python Core First:** Keep standalone modules under `projects/` dependency-free (Python 3.11+ stdlib) where possible, with any optional dependencies isolated behind clear fallbacks.
2. **Strict CSP Compliance:** `vercel.json` enforces `default-src 'self'; script-src 'self'; style-src 'self'`. Never add inline `<style>` tags, `style=` attributes, `on*=` event handlers, or executable inline `<script>` tags in `index.html`, `projects.html`, or `demo.html` (only `type="application/ld+json"` structured data is permitted).
3. **Resume & Catalog Sync:** If resume content changes, regenerate and verify `resume.pdf` with:
   ```bash
   python scripts/build_resume.py
   python scripts/build_resume.py --check
   ```
4. **No Secrets:** Never commit API keys, tokens, credentials, or `.env*` files.

## Verification Gates (Required Before PR)

Run the full CI verification suite locally before submitting changes:

```bash
python -W error -m pytest tests projects/ai-resume-analyzer/test_analyze.py -v
python scripts/run_benchmarks.py
python scripts/build_resume.py --check
python projects/appsec-policy-gate/scanner.py projects/
```

When adding or modifying a module in `projects/`, add unit tests in `tests/`, update `CHANGELOG.md` and `README.md`, and verify all static manifest/sitemap/HTML checks pass in `.github/workflows/ci.yml`.
