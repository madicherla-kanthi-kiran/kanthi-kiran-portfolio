# Architecture Overview — Kanthi Kiran Engineering Portfolio

## System Topology

```mermaid
flowchart LR
  User["Browser Client"] -->|"HTTPS + Strict CSP (script-src 'self')"| Vercel["Vercel Static Edge Hosting"]
  Vercel --> Home["index.html (Hero, 3-Theme Switcher, Command Palette)"]
  Vercel --> Catalog["projects.html (21+ Verified Systems Explorer)"]
  Vercel --> Workbench["demo.html (8 Zero-Backend Browser Labs)"]
  Vercel --> Resume["resume.html / resume.pdf (Single-Page ATS PDF)"]
  Home & Catalog & Workbench --> Data["assets/js/data.js + main.js + playgrounds.js"]
  Home -->|Optional Health Probe| Render["Render Python API (backend/app.py)"]
  Catalog --> GitHub["madicherla-kanthi-kiran Repositories (11 Active Systems)"]
```

## Key Layers

1. **Presentation & Security Edge (`vercel.json`, `index.html`, `projects.html`, `demo.html`)**
   - Strict CSP forbids inline scripts and inline styles (`StrictCSPParser` enforced in `.github/workflows/ci.yml`).
   - Three persistent themes (`dark`, `midnight`, `light`) adapt CSS custom properties and the Canvas neural constellation without runtime framework overhead.
2. **Core Python System Modules (`projects/`)**
   - 25 dependency-light Python modules across RAG, Quantized Vector Search, Computer Vision, QUBO/QAOA Optimization, Circuit Breakers, Token-Bucket Rate Limiting, AppSec AST Scanning, and MLOps Drift Detection.
3. **Deterministic ATS Resume Builder (`scripts/build_resume.py`, `scripts/resume_data.json`)**
   - Compiles both printable `resume.html` and single-page US-Letter `resume.pdf` with exact Adobe Helvetica glyph-width wrapping and embedded PDF link annotations.
4. **Automated CI Verification (`.github/workflows/ci.yml`)**
   - Executes `pytest -W error`, deterministic micro-benchmarks (`scripts/run_benchmarks.py`), `build_resume.py --check`, AppSec AST scanning, manifest/XML/JSON validation, and strict HTML/CSP checks on every push.
