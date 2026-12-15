# Security Policy

## Supported Scope

This security policy applies to the production portfolio site (`https://kanthi-kiran.vercel.app/`) and the standalone Python utility projects maintained in this repository:

- Static web entrypoints and assets (`index.html`, `projects.html`, `assets/`, `manifest.json`, `vercel.json`)
- Python project modules under `projects/` and automated test suites under `tests/`
- CI/CD and static policy gate workflows under `.github/workflows/`

Third-party platform infrastructure (such as Vercel edge hosting or GitHub Actions runners) and locally generated sample artifacts (`expenses.json`, `applications.json`, `cleaned.csv`) are outside the scope of this repository.

## Responsible Disclosure

If you discover a security vulnerability, misconfiguration, or policy bypass, please report it privately before public disclosure:

- **Contact:** `kanthikiran.22mis7234@vitapstudent.ac.in`
- **Subject line:** `[SECURITY] kanthi-kiran-portfolio: <short summary>`
- **Please include:** affected file or URL path, reproduction steps or proof-of-concept, and potential impact.

You can expect an acknowledgment within 72 hours and a status update as a fix is validated and deployed.

## Threat Model & Controls

The portfolio is engineered as a zero-backend static web application paired with self-contained standard-library-first Python tools, minimizing attack surface by design:

1. **Strict Content Security Policy (CSP):**
   - Deployed globally via `vercel.json` without `'unsafe-inline'` or `'unsafe-eval'`:
     `default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'; upgrade-insecure-requests`
   - Prevents reflected/stored XSS from inline script injection, blocks plugin execution, and prevents clickjacking.

2. **Transport & Browser Hardening Headers:**
   - `Strict-Transport-Security: max-age=63072000; includeSubDomains; preload`
   - `X-Content-Type-Options: nosniff`
   - `X-Frame-Options: DENY`
   - `Referrer-Policy: strict-origin-when-cross-origin`
   - `Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), usb=()`

3. **Zero Backend Secrets:**
   - No server-side database, session tokens, OAuth client secrets, or API keys are stored or required in the static site or repository.
   - `.gitignore` excludes `.env*` files so local environment files cannot be committed accidentally.

4. **Automated AST & Entropy Policy Gate:**
   - Every push and pull request runs `projects/appsec-policy-gate/scanner.py` against `projects/` in CI to detect unsafe AST patterns (e.g., dynamic code execution, shell injection sinks) and high-entropy secret-like literals.
   - CI additionally validates JSON, TOML, and XML integrity and runs `pytest` verification suites.
