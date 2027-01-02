# Madicherla Kanthi Kiran — Systems, AI/ML & AppSec Engineering Portfolio

[![CI](https://github.com/madicherla-kanthi-kiran/kanthi-kiran-portfolio/actions/workflows/ci.yml/badge.svg)](https://github.com/madicherla-kanthi-kiran/kanthi-kiran-portfolio/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> Zero-backend, strict-CSP static engineering workbench paired with pure-Python AI/ML, RAG, Computer Vision, Quantum Optimization, Distributed Resilience, and AppSec systems — verified by **74 automated tests** and **8 deterministic micro-benchmarks**.

[![Portfolio](https://img.shields.io/badge/Live_Portfolio-kanthi--kiran.vercel.app-0F2942?style=flat-square)](https://kanthi-kiran.vercel.app)
[![8-Lab Workbench](https://img.shields.io/badge/Live_Workbench-8_Interactive_Labs-1D4ED8?style=flat-square)](https://kanthi-kiran.vercel.app/demo.html)
[![Systems Catalog](https://img.shields.io/badge/Systems_Catalog-29_Systems-0369A1?style=flat-square)](https://kanthi-kiran.vercel.app/projects.html)
[![ATS Resume](https://img.shields.io/badge/Resume-ATS_PDF-047857?style=flat-square)](https://kanthi-kiran.vercel.app/resume.pdf)
[![Tests](https://img.shields.io/badge/Pytest-74%2F74_Passing-16A34A?style=flat-square)](#3-step-quickstart)

---

## Executive Summary

- **Engineer:** **Madicherla Kanthi Kiran** — M.Tech Integrated CSE, VIT-AP University (2022–2027) · **CGPA: 8.52/10** · **0 backlogs**
- **Availability:** **1-Year Internship (July 2026 – July 2027)** · College NOC ready · **Hyderabad, Chennai, Bengaluru, or Remote**
- **Engineering Philosophy:** Standard-library-first systems ([ADR-001](docs/adr/001-pure-python-core.md)), strict CSP static web delivery ([ADR-002](docs/adr/002-strict-csp-static-workbench.md)), and deterministic sandbox/resilience boundaries ([ADR-003](docs/adr/003-windows-sandbox-and-resilience-boundaries.md)).

### Live Links & Profiles

| Resource | Link |
|---|---|
| **Portfolio Home** | [kanthi-kiran.vercel.app](https://kanthi-kiran.vercel.app) |
| **18-System Catalog** | [kanthi-kiran.vercel.app/projects.html](https://kanthi-kiran.vercel.app/projects.html) |
| **8-Lab Live Workbench** | [kanthi-kiran.vercel.app/demo.html](https://kanthi-kiran.vercel.app/demo.html) |
| **ATS-Verified Resume PDF** | [kanthi-kiran.vercel.app/resume.pdf](https://kanthi-kiran.vercel.app/resume.pdf) |
| **GitHub** | [github.com/madicherla-kanthi-kiran](https://github.com/madicherla-kanthi-kiran) |
| **LinkedIn** | [linkedin.com/in/kanthi-kiran-04a02b25a](https://www.linkedin.com/in/kanthi-kiran-04a02b25a) |
| **LeetCode** | [leetcode.com/u/kanthikiran1234](https://leetcode.com/u/kanthikiran1234/) |
| **HackerRank** | [hackerrank.com/profile/kanthikiran_22m1](https://www.hackerrank.com/profile/kanthikiran_22m1) |

---

## 3-Step Quickstart

Core Python modules have **zero mandatory third-party runtime dependencies** (`pyproject.toml`). Install dev tooling only for running `pytest` and optional lint/CV/spreadsheet extras.

```powershell
# 1. Clone and install dev/test dependencies (Python >= 3.11)
git clone https://github.com/madicherla-kanthi-kiran/kanthi-kiran-portfolio.git
cd kanthi-kiran-portfolio
pip install -r requirements.txt

# 2. Run the full 74-test verification suite with warnings treated as errors
python -W error -m pytest tests projects/ai-resume-analyzer/test_analyze.py -v

# 3. Run deterministic benchmarks, ATS resume verification, and AppSec policy gate
python scripts/run_benchmarks.py
python scripts/build_resume.py --check
python projects/appsec-policy-gate/scanner.py projects/ --fail-on high
```

---

## Verified Metrics & Benchmarks

### Engineering Outcomes

| System / Milestone | Verified Metric | Evidence |
|---|---|---|
| **Honeywell_ECO** (External Flagship) | **19% HVAC energy saving** · **47/47 tests passed** | [Honeywell_ECO Repo](https://github.com/madicherla-kanthi-kiran/Honeywell_ECO) |
| **Early Lung Cancer Detection** | Inception V3 + Random Forest + SMOTE (methods project) | [Portfolio Catalog](assets/js/data.js#L61-L84) |
| **Portfolio Verification Suite** | **74 / 74 tests passing** (`python -W error -m pytest`) | [CI Workflow](.github/workflows/ci.yml) · [`tests/`](tests) |
| **Problem Solving & Credentials** | **60 tested DSA problems** (dsa-practice repo) · **690 tests across the public GitHub profile** · **9 verified certificates** | [Certificates Data](assets/js/data.js#L568-L623) |
| **ATS Resume Generator** | **1 page · 12 clickable links · 4,348 extracted chars** | [`scripts/build_resume.py`](scripts/build_resume.py) |

### Deterministic Micro-Benchmarks (`scripts/run_benchmarks.py`)

Measured across all 8 core modules in [`scripts/run_benchmarks.py`](scripts/run_benchmarks.py) (`101.855 ms` observed locally; `116.171 ms` baseline depending on CPU frequency):

| # | Benchmark | Module | Time (ms) | Deterministic Metrics |
|---|---|---|---:|---|
| 1 | RAG Hybrid Search | [`projects/mini-rag-search/rag.py`](projects/mini-rag-search/rag.py) | 0.825 | `corpus_docs=50`, `top_doc=0`, `ndcg_at_5=1.0` |
| 2 | VisionGuard CV | [`projects/defect-detector/detect.py`](projects/defect-detector/detect.py) | 9.274 | `resolution=64x64`, `grade=A`, `defect_regions=1`, `defect_area_percent=1.56` |
| 3 | QUBO / QAOA Lab | [`projects/qubo-qaoa-lab/optimizer.py`](projects/qubo-qaoa-lab/optimizer.py) | 3.377 | `exact_energy=-4.0`, `sa_energy=-4.0`, `qaoa_expectation=-3.229816` |
| 4 | Vector Index (Int8) | [`projects/vector-index/index.py`](projects/vector-index/index.py) | 87.682 | `vectors=400`, `recall_at_10=0.99`, `compression_ratio=6.4` |
| 5 | Circuit Breaker | [`projects/circuit-breaker/breaker.py`](projects/circuit-breaker/breaker.py) | 0.566 | `ok_calls=500`, `tripped_state=OPEN`, `recovered_state=CLOSED`, `trips=1` |
| 6 | Rate Limiter | [`projects/rate-limiter/limiter.py`](projects/rate-limiter/limiter.py) | 0.027 | `burst_allowed=20`, `refill_allowed=10` |
| 7 | Attention Scratch | [`projects/attention-from-scratch/attention.py`](projects/attention-from-scratch/attention.py) | 0.077 | `seq_len=8`, `head_dim=2`, `row0_col0=6.514` |
| 8 | Quantum Simulator | [`projects/quantum-circuit-simulator/simulator.py`](projects/quantum-circuit-simulator/simulator.py) | 0.027 | `bell_probs={'00': 0.5, '01': 0.0, '10': 0.0, '11': 0.5}` |

---

## Architecture

```mermaid
flowchart LR
    Visitor --> Site[Static site on Vercel: index / projects / demo]
    Site --> Labs[8 client-side labs]
    Site --> Catalog[18-system catalog from data.js]
    Backend[FastAPI backend on Render] --> Site
    Modules[Python project modules] --> Tests[pytest suites + link audit in CI]
    Scripts[Benchmark + resume scripts] --> Tests
```

```text
kanthi-kiran-portfolio/
├── index.html                  # Primary portfolio landing page (structured JSON-LD, Ctrl+K palette)
├── projects.html               # 18-system catalog UI driven by assets/js/data.js
├── demo.html                   # 8-lab interactive client-side engineering workbench
├── vercel.json                 # Strict CSP (no unsafe-inline/unsafe-eval), HSTS, XFO, Permissions-Policy
├── assets/
│   ├── css/styles.css          # External stylesheet (strict style-src 'self' compliant)
│   └── js/
│       ├── data.js             # Single source of truth for 18 catalog systems, 6 skill groups, 9 certs, 8 labs
│       ├── main.js             # DOM-safe UI renderer (el()/textContent, safeUrl(), SVG fallback URIs)
│       └── playgrounds.js      # Client-side implementations for all 8 interactive labs (Canvas2D + SVG NS)
├── projects/                   # 25 standalone Python modules (stdlib-first, optional accelerators)
├── scripts/
│   ├── run_benchmarks.py       # 8-module deterministic benchmark suite with JSON output
│   └── build_resume.py         # Pure-Python US-Letter PDF generator + --check ATS verifier
├── tests/                      # 11 pytest suites (72 tests) + ai-resume-analyzer/test_analyze.py (2 tests)
└── docs/                       # ADRs (001–003), THREAT_MODEL.md, FAILURE_MODES.md, brand profile
```

---

## Interactive 8-Lab Live Workbench (`demo.html`)

Every lab runs 100% client-side with zero backend calls under strict CSP (`script-src 'self'`, `style-src 'self'`, `connect-src 'self'`):

| Lab | URL Hash | Interactive Capabilities | Backing Python Module |
|---|---|---|---|
| **1. Hybrid RAG Search** | [`demo.html#rag`](https://kanthi-kiran.vercel.app/demo.html#rag) | Okapi BM25 + TF-IDF cosine + tunable RRF alpha slider, empty-corpus guard | [`projects/mini-rag-search/rag.py`](projects/mini-rag-search/rag.py) |
| **2. VisionGuard CV** | [`demo.html#vision`](https://kanthi-kiran.vercel.app/demo.html#vision) | Synthetic 128×128 weave frames, 3×3 Sobel convolution, BFS boxes, A/B/Reject grade | [`projects/defect-detector/detect.py`](projects/defect-detector/detect.py) |
| **3. Quantum Bell & Noise** | [`demo.html#quantum`](https://kanthi-kiran.vercel.app/demo.html#quantum) | 2-qubit H/X/Z/CNOT gates + Depolarizing & Bit-Flip noise sliders | [`projects/quantum-circuit-simulator/simulator.py`](projects/quantum-circuit-simulator/simulator.py) · [`projects/quantum-noise/noise.py`](projects/quantum-noise/noise.py) |
| **4. Quantum QUBO** | [`demo.html#qubo`](https://kanthi-kiran.vercel.app/demo.html#qubo) | 5-node SVG graph comparing exact $2^5$ ground state vs Simulated Annealing | [`projects/qubo-qaoa-lab/optimizer.py`](projects/qubo-qaoa-lab/optimizer.py) |
| **5. AppSec Auditor** | [`demo.html#appsec`](https://kanthi-kiran.vercel.app/demo.html#appsec) | Shannon entropy & NIST 800-63B scorer, AST SAST & HTTP header policy audit | [`projects/appsec-policy-gate/scanner.py`](projects/appsec-policy-gate/scanner.py) · [`projects/password-strength/checker.py`](projects/password-strength/checker.py) |
| **6. Rate Limiter & Breaker** | [`demo.html#ratelimit`](https://kanthi-kiran.vercel.app/demo.html#ratelimit) | Monotonic Token Bucket burst simulator + `CLOSED`/`OPEN`/`HALF_OPEN` breaker | [`projects/circuit-breaker/breaker.py`](projects/circuit-breaker/breaker.py) · [`projects/rate-limiter/limiter.py`](projects/rate-limiter/limiter.py) |
| **7. SmartATS & DAG** | [`demo.html#ats-dag`](https://kanthi-kiran.vercel.app/demo.html#ats-dag) | Boundary-safe resume matcher (`JavaScript != Java`) + topological wave DAG animator | [`projects/ai-resume-analyzer/analyze.py`](projects/ai-resume-analyzer/analyze.py) · [`projects/agent-dag-runner/dag_runner.py`](projects/agent-dag-runner/dag_runner.py) |
| **8. Attention & Vector Index** | [`demo.html#attention`](https://kanthi-kiran.vercel.app/demo.html#attention) | Scaled dot-product softmax heatmap + float64 vs int8 quantized cosine recall | [`projects/attention-from-scratch/attention.py`](projects/attention-from-scratch/attention.py) · [`projects/vector-index/index.py`](projects/vector-index/index.py) |

---

## Complete Project Inventory (25 Repo Modules + External Flagships)

### 1. AI / ML, GenAI & Retrieval (7 Repo Modules)

| Module | Path | Key Capabilities |
|---|---|---|
| **Mini RAG Search** | [`projects/mini-rag-search/rag.py`](projects/mini-rag-search/rag.py) | Word-overlap chunker, Okapi BM25, TF-IDF cosine, Reciprocal Rank Fusion (RRF), P@K/MRR/NDCG@K |
| **Vector Index (Int8)** | [`projects/vector-index/index.py`](projects/vector-index/index.py) | Exact float64 cosine search vs per-vector int8 scalar quantization (`6.4x` memory reduction) |
| **Attention From Scratch** | [`projects/attention-from-scratch/attention.py`](projects/attention-from-scratch/attention.py) | Scaled dot-product Transformer attention $\text{softmax}(QK^T / \sqrt{d_k})V$ in pure Python |
| **ML From Scratch** | [`projects/ml-from-scratch/logistic.py`](projects/ml-from-scratch/logistic.py) | Logistic regression trained via gradient descent with zero external ML libraries |
| **Neural Network Scratch** | [`projects/neural-network-scratch/nn.py`](projects/neural-network-scratch/nn.py) | 2-2-1 MLP solving non-linear XOR via chain-rule backpropagation |
| **SmartATS Resume Analyzer** | [`projects/ai-resume-analyzer/analyze.py`](projects/ai-resume-analyzer/analyze.py) | Boundary-safe NLP skill matcher (`JavaScript != Java`), gap diffing, weighted score, unit tests |
| **Agent DAG Runner** | [`projects/agent-dag-runner/dag_runner.py`](projects/agent-dag-runner/dag_runner.py) | `graphlib` pre-flight cycle detection, `asyncio` wave fan-out, exponential backoff, `_LocalTimerLoop` fallback |

### 2. Computer Vision (1 Repo Module + 3 Flagship Vision Systems)

| System | Path / Reference | Key Capabilities |
|---|---|---|
| **VisionGuard Defect Detector** | [`projects/defect-detector/detect.py`](projects/defect-detector/detect.py) | Pure-Python 3×3 Sobel edge gradients, Otsu thresholding, iterative BFS bounding boxes, A/B/Reject grading |
| **Early Lung Cancer Detection** | [Catalog Entry](assets/js/data.js#L61-L84) | Inception V3 embeddings + SMOTE class balancing + Random Forest (methods project, ROC-AUC/F1) |
| **Cloth Defect & Textile Marketplace** | [Catalog Entry](assets/js/data.js#L86-L109) | CNN fabric defect & fiber classifier (Cotton/Silk/Wool) integrated with listing quality grades |
| **Air Canvas Touchless Drawing** | [Catalog Entry](assets/js/data.js#L410-L432) | Real-time OpenCV + MediaPipe 21-point hand-landmark gesture tracking |

### 3. Quantum Computing & Optimization (4 Repo Modules)

| Module | Path | Key Capabilities |
|---|---|---|
| **Quantum Circuit Simulator** | [`projects/quantum-circuit-simulator/simulator.py`](projects/quantum-circuit-simulator/simulator.py) | Pure-Python 2-qubit statevector engine (`H`, `X`, `Z`, `CNOT`), Bell state entanglement (`50/50`) |
| **Quantum Noise Lab** | [`projects/quantum-noise/noise.py`](projects/quantum-noise/noise.py) | Depolarizing and bit-flip noise channels measuring expectation $\langle Z \rangle$ shrinkage |
| **QUBO & QAOA Lab** | [`projects/qubo-qaoa-lab/optimizer.py`](projects/qubo-qaoa-lab/optimizer.py) | Max-Cut & task allocation QUBO builder, exact $2^n$ solver, Simulated Annealing, 1-layer QAOA statevector |
| **QUBO Optimizer** | [`projects/qubo-optimizer/optimizer.py`](projects/qubo-optimizer/optimizer.py) | Exact combinatorial search vs Simulated Annealing Max-Cut baseline |

### 4. AppSec & Zero-Trust Security (4 Repo Modules)

| Module | Path | Key Capabilities |
|---|---|---|
| **AppSec Policy Gate** | [`projects/appsec-policy-gate/scanner.py`](projects/appsec-policy-gate/scanner.py) | Python AST SAST (`SEC001`–`SEC005`), regex + Shannon entropy secrets (`SECRET001`–`SECRET005`), HTTP header audit (`HDR001`–`HDR006`), SARIF v2.1.0 |
| **AppSec Scanner** | [`projects/appsec-scanner/scanner.py`](projects/appsec-scanner/scanner.py) | Lightweight standalone scanner for hardcoded secrets, dangerous calls, and weak crypto |
| **Webhook HMAC Gateway** | [`projects/webhook-gateway/gateway.py`](projects/webhook-gateway/gateway.py) | Constant-time `hmac.compare_digest`, 300s timestamp window, bounded `ReplayCache`, log-safe reasons, RBAC |
| **Password Strength Checker** | [`projects/password-strength/checker.py`](projects/password-strength/checker.py) | Entropy calculation, keyboard-walk & sequential pattern penalties, passphrase scoring |

### 5. Distributed Resilience & MLOps (4 Repo Modules)

| Module | Path | Key Capabilities |
|---|---|---|
| **Circuit Breaker** | [`projects/circuit-breaker/breaker.py`](projects/circuit-breaker/breaker.py) | Thread-safe sliding-window failure-rate breaker (`CLOSED`/`OPEN`/`HALF_OPEN`), probes, fallback, 9 unit tests |
| **API Rate Limiter** | [`projects/rate-limiter/limiter.py`](projects/rate-limiter/limiter.py) | Monotonic `TokenBucket`, `SlidingWindowLog`, `LeakyBucket`, `CircuitBreaker`, and TTL `TenantLimiterStore` |
| **MLOps Drift Gate** | [`projects/mlops-drift/drift.py`](projects/mlops-drift/drift.py) | Quantile Population Stability Index (PSI), 2-sample KS statistic, Expected Calibration Error (ECE), rollback gate |
| **Telemetry Anomaly Pipeline** | [`projects/telemetry-anomaly/anomaly.py`](projects/telemetry-anomaly/anomaly.py) | Warmup-guarded EWMA mean/variance spike detector + fixed-capacity `RingBuffer` (`p50`/`p95`/`p99`) |

### 6. Backend Services & Developer CLI Automation (5 Repo Modules)

| Module | Path | Key Capabilities |
|---|---|---|
| **Notes REST API** | [`projects/notes-api/app.py`](projects/notes-api/app.py) | Zero-dependency stdlib `HTTPServer` + thread-safe `NotesStore` (`GET /health`, `GET/POST /notes`, `GET/DELETE /notes/<id>`) |
| **Excel / CSV Data Cleaner** | [`projects/excel-cleaner/clean.py`](projects/excel-cleaner/clean.py) | Deduplication, `snake_case` headers, whitespace trimming, JSON missing-value report (`pandas` + stdlib CSV fallback) |
| **Expense Tracker** | [`projects/expense-tracker/expenses.py`](projects/expense-tracker/expenses.py) | UTF-8 JSON persistence with category aggregation and negative/empty input guards |
| **Job Application Tracker** | [`projects/job-tracker/tracker.py`](projects/job-tracker/tracker.py) | CLI application pipeline tracker with stage validation and summary stats |
| **Study Planner** | [`projects/study-planner/planner.py`](projects/study-planner/planner.py) | Balanced multi-day topic scheduler with automated revision/practice slots |

### 7. External Flagship Repositories

| Repository | Stack | Verified Impact |
|---|---|---|
| [**Honeywell_ECO**](https://github.com/madicherla-kanthi-kiran/Honeywell_ECO) | Python · EnergyPlus · MCP · Pytest | Multi-agent HVAC setpoint optimization cutting building energy demand by **19%** (**47/47 tests** passed) |
| [**Ziptrrip-Todo-Application**](https://github.com/madicherla-kanthi-kiran/Ziptrrip-Todo-Application) | React · Node.js · Express · REST API | Full-stack CRUD task management platform with client-side routing and REST validation |

---

## Commands & Verification

```powershell
# Run full test suite (74 tests across tests/ and projects/ai-resume-analyzer/)
python -W error -m pytest tests projects/ai-resume-analyzer/test_analyze.py -v

# Run 8 deterministic micro-benchmarks (prints Markdown table + JSON_METRICS)
python scripts/run_benchmarks.py

# Regenerate or verify the single-page ATS resume PDF (1 page, 12 links, 4,348 chars)
python scripts/build_resume.py --check

# Run AppSec Policy Gate on projects/ (JSON or SARIF v2.1.0 output, fail on high severity)
python projects/appsec-policy-gate/scanner.py projects/ --fail-on high
python projects/appsec-policy-gate/scanner.py projects/ --sarif --fail-on high
```

---

## Troubleshooting

- **Opening `index.html` or `demo.html` via `file://`:** Serve the repo over local HTTP (`python -m http.server 8000`) so browser origin checks, `manifest.json`, and hash navigation behave identically to Vercel production.
- **Windows sandbox loopback restrictions (`WinError 10013` / `EACCES`):** Restricted Windows sandboxes that block `AF_INET` loopback socket binding are handled automatically by `_LocalTimerLoop` in [`projects/agent-dag-runner/dag_runner.py`](projects/agent-dag-runner/dag_runner.py) and `_verify_notes_lifecycle_via_streams()` in [`tests/test_secondary_projects.py`](tests/test_secondary_projects.py).
- **Optional dependencies (`cv2`, `pandas`, `openpyxl`):** Core pipelines in [`defect-detector/detect.py`](projects/defect-detector/detect.py) and [`excel-cleaner/clean.py`](projects/excel-cleaner/clean.py) automatically fall back to pure Python when optional packages are not installed.
- **`appsec-policy-gate` medium entropy finding:** Scanning `projects/` reports `0` high-severity issues and `1` expected medium entropy finding (`SECRET005`, `4.7` bits) on the lowercase alphabet constant in [`projects/password-strength/checker.py`](projects/password-strength/checker.py); use `--fail-on high` in CI gates.

---

## Documentation, Architecture & Security

- **Architecture Decision Records:**
  - [ADR 001: Pure Python Core](docs/adr/001-pure-python-core.md)
  - [ADR 002: Strict CSP & Static Workbench](docs/adr/002-strict-csp-static-workbench.md)
  - [ADR 003: Windows Sandbox & Resilience Boundaries](docs/adr/003-windows-sandbox-and-resilience-boundaries.md)
- **Security & Reliability:** [Threat Model](docs/THREAT_MODEL.md) · [Failure Modes](docs/FAILURE_MODES.md) · [Security Policy](SECURITY.md)
- **Brand & Community:** [GitHub Profile README](docs/brand/GITHUB_PROFILE_README.md) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)
