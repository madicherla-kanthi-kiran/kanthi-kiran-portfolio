# Changelog

## 2026-12-15 — Unified 25-Module Release & Live 8-Lab Workbench

### Added
- **25-Module Engineering Suite (`projects/`):** Unified standalone Python modules spanning AI/ML & LLM systems (`mini-rag-search`, `ai-resume-analyzer`, `attention-from-scratch`, `ml-from-scratch`, `neural-network-scratch`, `vector-index`, `mlops-drift`), Computer Vision (`defect-detector`), Quantum Simulation & Optimization (`quantum-circuit-simulator`, `quantum-noise`, `qubo-optimizer`, `qubo-qaoa-lab`), Distributed Systems & Resilience (`circuit-breaker`, `rate-limiter`, `agent-dag-runner`, `webhook-gateway`, `telemetry-anomaly`), AppSec (`appsec-scanner`, `appsec-policy-gate`, `password-strength`), and Automation/CLI/API utilities (`excel-cleaner`, `expense-tracker`, `job-tracker`, `notes-api`, `study-planner`).
- **Live Engineering Workbench (`demo.html` & `assets/js/playgrounds.js`):** Added 8 interactive client-side algorithm labs (Hybrid RAG, Sobel VisionGuard CV, Quantum Bell & Noise, QUBO Max-Cut, AppSec SAST, Rate Limiter & Circuit Breaker, SmartATS DAG, and Attention & Int8 Vector Index) compliant with strict CSP.
- **Deterministic ATS Resume Builder (`scripts/build_resume.py`):** Added pure-Python stdlib single-page PDF generator and `--check` verifier producing `resume.pdf`.
- **Deterministic Benchmark Runner (`scripts/run_benchmarks.py`):** Added 8-module micro-benchmark suite emitting Markdown tables and JSON metrics.

### Changed & Hardened
- **Deployment & Web Manifest (`vercel.json`, `manifest.json`, `sitemap.xml`):** Preserved strict CSP (zero `'unsafe-inline'`/`'unsafe-eval'`), HSTS, and browser security headers; added `/resume.pdf` inline `Content-Disposition` and `Cache-Control` headers; fixed UTF-8 encoding and added `icons` and `shortcuts` (`demo.html`, `projects.html`) in `manifest.json`; added `demo.html` to `sitemap.xml`.
- **CI/CD Pipeline (`.github/workflows/ci.yml`):** Upgraded CI gates to run `python -W error -m pytest tests projects/ai-resume-analyzer/test_analyze.py -v`, `scripts/run_benchmarks.py`, `scripts/build_resume.py --check`, `projects/appsec-policy-gate/scanner.py projects/`, static JSON/TOML/XML validation, strict HTML/CSP and local-asset checks across `index.html`, `projects.html`, and `demo.html`, and repository hygiene checks.
