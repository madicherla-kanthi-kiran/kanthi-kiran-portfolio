# ADR 002: Strict CSP & Zero-Backend Static Workbench

- **Status:** Accepted
- **Date:** 2026-12-15
- **Scope:** `vercel.json`, `index.html`, `projects.html`, `demo.html`, `assets/css/styles.css`, `assets/js/data.js`, `assets/js/main.js`, `assets/js/playgrounds.js`

---

## Context

The portfolio serves both as a recruiter-facing engineering showcase and as an interactive **8-Lab Engineering Workbench** (`demo.html`) executing Hybrid RAG search, Sobel edge convolution, Quantum statevector math, QUBO annealing, AppSec auditing, Token Bucket/Circuit Breaker simulation, SmartATS/DAG execution, and Transformer attention heatmaps directly in the browser.

Executing arbitrary user-editable inputs (such as RAG document corpora, resume/JD text, password strings, and HTTP header snippets) in a web application introduces Cross-Site Scripting (XSS), injection, and supply-chain risks if inline scripts, `eval()`, dynamic `innerHTML` templating, or permissive third-party CDNs are used.

---

## Decision

1. **Enforce a Strict Content Security Policy (CSP) globally via `vercel.json`:**
   ```text
   default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'; upgrade-insecure-requests
   ```
   - Zero `'unsafe-inline'` or `'unsafe-eval'` in `script-src` or `style-src`.
   - Zero third-party font, analytics, or JS CDN requests (`connect-src 'self'`, `font-src 'self'`).
   - All CSS resides in `assets/css/styles.css`; all JS resides in `assets/js/{data,main,playgrounds}.js`.

2. **Ban Unsafe DOM Sinks Across All Frontend JavaScript:**
   - Verified zero occurrences of `innerHTML`, `outerHTML`, `eval(`, `Function(`, `document.write`, or inline `style=` attributes across `*.html` and `assets/js/*.js`.
   - DOM nodes are constructed via `document.createElement()` (`el(tag, className, text)` setting `node.textContent`), cleared via `clearNode()`, and SVG graphs (Lab 4 QUBO 5-node topology) are created with `document.createElementNS()`.
   - Visualizers (Lab 2 VisionGuard CV and Lab 8 Attention Heatmap) render onto `<canvas>` 2D contexts.

3. **Enforce URL Allowlisting & Scoped SVG Data-URI Fallbacks:**
   - `safeUrl(raw, allowSvgData)` in `assets/js/main.js` (and `safeUrl(raw)` in `assets/js/playgrounds.js`) rejects protocol-relative `//` URLs and restricts explicit schemes to `https:`, `http:`, `mailto:`, and `tel:`.
   - `data:image/svg+xml` URIs are permitted exclusively when `allowSvgData` is `true` for deterministic local image fallbacks (`buildPortraitFallbackSvg()` and `buildCertificateFallbackSvg()`), with text sanitized via `escapeSvgText()`, matching `img-src 'self' data:`.

4. **Ship Companion Transport & Browser Hardening Headers (`vercel.json`):**
   - `Strict-Transport-Security: max-age=63072000; includeSubDomains; preload`
   - `X-Content-Type-Options: nosniff`
   - `X-Frame-Options: DENY`
   - `Referrer-Policy: strict-origin-when-cross-origin`
   - `Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), usb=()`

---

## Consequences

### Positive
- **Zero-backend cost ($0) & zero server attack surface:** All 8 labs run deterministically in client memory with no API keys, databases, or server-side execution sinks.
- **Defense-in-depth against XSS:** Even if malicious text is pasted into Lab 1 (RAG), Lab 5 (AppSec), or Lab 7 (SmartATS), `textContent` escaping plus `script-src 'self'` blocks script execution.
- **Self-auditable policy compliance:** `projects/appsec-policy-gate/scanner.py` (`audit_http_headers()`) and Lab 5's client-side auditor enforce the same header baseline deployed in `vercel.json`.

### Trade-offs & Constraints
- Inline `<script>` or `<style>` attributes cannot be added without breaking CSP; dynamic styling must toggle CSS classes defined in `assets/css/styles.css`.
- Note: `index.html` includes a static `<script type="application/ld+json">` Person schema block, which is non-executable metadata (`application/ld+json`) ignored by JS execution engines.
- Local testing should use an HTTP server (`python -m http.server`) rather than `file://` to accurately reflect origin and manifest behavior.
