(function () {
  "use strict";

  var REPO_TREE = "https://github.com/madicherla-kanthi-kiran/kanthi-kiran-portfolio/tree/main/projects/";

  window.PORTFOLIO_DATA = {
    email: "rockingkanthi12345@gmail.com",
    academicEmail: "kanthikiran.22mis7234@vitapstudent.ac.in",
    phone: "+91 9347902449",
    whatsappNumber: "919347902449",
    githubProfile: "https://github.com/madicherla-kanthi-kiran",
    githubRepo: "https://github.com/madicherla-kanthi-kiran/kanthi-kiran-portfolio",
    linkedin: "https://www.linkedin.com/in/kanthi-kiran-04a02b25a",
    leetcode: "https://leetcode.com/u/kanthikiran1234/",
    hackerrank: "https://www.hackerrank.com/profile/kanthikiran_22m1",

    roles: [
      "AI / ML & Computer Vision Engineer",
      "GenAI, RAG & MCP Agent Builder",
      "Resilient Backend & MLOps Developer",
      "Quantum QUBO & AppSec Engineer",
      "Full-Stack Software Engineer"
    ],

    projectCategories: [
      { id: "all", label: "All" },
      { id: "cv", label: "AI / CV" },
      { id: "genai", label: "GenAI & Agents" },
      { id: "quantum", label: "Quantum & Security" },
      { id: "resilience", label: "Resilience & MLOps" },
      { id: "fullstack", label: "Full-Stack & Systems" }
    ],

    projects: [
      {
        id: "nexus-ai-workspace",
        title: "Nexus AI — Enterprise Hybrid RAG SaaS",
        badge: "Flagship SaaS",
        verifiedBadge: "9/9 Pytest · SSE + MRR 1.0",
        categories: ["genai", "fullstack"],
        featured: true,
        summary: "Multi-tenant enterprise AI workspace uniting BM25 + 256-dim hashed vector search + RRF citations, SSE streaming chat, 4-tier workspace RBAC, SHA-256 API keys, and React + TypeScript analytics.",
        problem: "Organizations deploying RAG need strict tenant isolation, citation verification to prevent hallucinations, real-time SSE streaming, programmatic API keys, and zero external API lock-in.",
        architecture: [
          "PBKDF2 + PyJWT auth & 4-role RBAC",
          "Sliding-window chunker + BM25 + NumPy vector RRF",
          "0.22 confidence gate & SSE token streaming",
          "SHA-256 scoped X-API-Key gateway & rate limiter",
          "React 18 + TS Chat, Chunk Drawer & SVG Analytics"
        ],
        stack: ["FastAPI", "SSE Streaming", "SQLAlchemy 2.x", "React 18", "TypeScript", "NumPy"],
        metrics: [
          { label: "Backend Suite", value: "9 / 9 Passed" },
          { label: "Retrieval Eval", value: "1.0 MRR / 1.0 NDCG@3" },
          { label: "Latency", value: "0.30 ms Avg Search" }
        ],
        github: "https://github.com/madicherla-kanthi-kiran/nexus-ai-workspace",
        playground: "demo.html#rag"
      },
      {
        id: "visionforge-inspection",
        title: "VisionForge — Industrial CV Inspection",
        badge: "Flagship Vision",
        verifiedBadge: "7/7 Pytest · ROC AUC 1.0",
        categories: ["cv", "fullstack"],
        featured: true,
        summary: "Automated optical inspection (AOI) platform with 4 pure-NumPy modes (Sobel, Otsu Adaptive, Local Contrast MAD, and 3-way NMS Ensemble), Batch QC, canvas bounding-box overlays, ROC curves, and sanitized CSV export.",
        problem: "Factory surface inspection requires comparing multiple deterministic detectors and multi-detector consensus side-by-side with ground-truth IoU, confusion matrices, and threshold sensitivity tuning.",
        architecture: [
          "Synthetic PCB, metal & wafer defect generator",
          "Sobel, Otsu, MAD & 3-way NMS Ensemble fusion",
          "8-connected sparse BFS bounding boxes & heatmaps",
          "Batch QC + Greedy IoU, F1 & ROC AUC evaluator",
          "React Canvas BBox overlay & formula-safe CSV export"
        ],
        stack: ["FastAPI", "NumPy", "Pillow", "SQLAlchemy", "React 18", "TypeScript"],
        metrics: [
          { label: "Backend Suite", value: "7 / 7 Passed" },
          { label: "ROC AUC / F1", value: "1.00 / 1.00 Bench" },
          { label: "Inference", value: "8.6–48.7 ms / frame" }
        ],
        github: "https://github.com/madicherla-kanthi-kiran/visionforge-inspection",
        playground: "demo.html#vision"
      },
      {
        id: "devflow-platform",
        title: "DevFlow — Real-Time Engineering Platform",
        badge: "Flagship Realtime",
        verifiedBadge: "5/5 Pytest · 6.4 ms WS Sync",
        categories: ["fullstack", "resilience"],
        featured: true,
        summary: "Organization-scoped engineering delivery suite featuring real-time WebSocket Kanban state synchronization, live presence, subtask checklists, comments, Ctrl+K switcher, notifications, and sprint velocity analytics.",
        problem: "Distributed engineering squads require instant board synchronization across browser sessions alongside role isolation, subtask tracking, audit trails, and deadline visibility.",
        architecture: [
          "JWT & 4-tier Org RBAC middleware",
          "Starlette WebSocket org-room pub/sub hub",
          "5-column Drag & Drop Kanban + subtask checklists",
          "Assignee notifications & immutable activity log",
          "Sprint Velocity API & Ctrl+K quick switcher"
        ],
        stack: ["FastAPI", "WebSockets", "SQLAlchemy WAL", "React 18", "TypeScript", "PyJWT"],
        metrics: [
          { label: "Backend + WS", value: "5 / 5 Passed" },
          { label: "WS Fan-Out", value: "6.42 ms Avg Latency" },
          { label: "Frontend Build", value: "Vite + TS Clean" }
        ],
        github: "https://github.com/madicherla-kanthi-kiran/devflow-platform",
        playground: null
      },
      {
        id: "honeywell-eco",
        title: "Eco-Loop Building Agents (Honeywell ECO)",
        badge: "MCP + Simulation",
        verifiedBadge: "47/47 Tests · 19% Saved",
        categories: ["genai", "resilience"],
        featured: true,
        summary: "EnergyPlus thermal simulation paired with hardened FastAPI MCP telemetry APIs, WebSocket streaming, strict Pydantic v2 allowlists, and sliding-window rate limiting to cut HVAC energy demand by 19%.",
        problem: "Static HVAC setpoints waste substantial commercial building energy across shifting occupancy and thermal load windows.",
        architecture: [
          "EnergyPlus thermal simulation bridge",
          "Hardened FastAPI + WebSocket telemetry server",
          "StrictBaseModel MCP tool allowlist & path guard",
          "Sliding-window rate limiter & non-root Docker",
          "Automated 47-test pytest regression suite"
        ],
        stack: ["Python", "FastAPI", "WebSockets", "EnergyPlus", "MCP", "Pytest"],
        metrics: [
          { label: "Energy Saving", value: "19%" },
          { label: "Test Suite", value: "47 / 47 Passed" },
          { label: "Security", value: "CSP + Path Guard" }
        ],
        github: "https://github.com/madicherla-kanthi-kiran/Honeywell_ECO",
        playground: null
      },
      {
        id: "lung-cancer",
        title: "Early Lung Cancer Detection",
        badge: "Medical Imaging",
        verifiedBadge: ">90% Accuracy · SMOTE",
        categories: ["cv"],
        featured: true,
        summary: "Hybrid Inception V3 feature extractor paired with Random Forest classification on histopathology slides using SMOTE class balancing.",
        problem: "Imbalanced histopathology datasets bias standard classifiers toward majority classes, risking missed early-stage malignancies.",
        architecture: [
          "Histopathology patch preprocessing",
          "Inception V3 deep embeddings",
          "SMOTE minority-class balancing",
          "Random Forest ensemble classifier",
          "Precision / Recall / F1 / ROC-AUC audit"
        ],
        stack: ["TensorFlow", "Inception V3", "Random Forest", "SMOTE", "Scikit-learn"],
        metrics: [
          { label: "Model Accuracy", value: ">90%" },
          { label: "Imbalance Fix", value: "SMOTE" },
          { label: "Validation", value: "ROC-AUC + F1" }
        ],
        github: null,
        playground: null
      },
      {
        id: "cloth-marketplace",
        title: "Cloth Defect Detection & Textile Marketplace",
        badge: "CV + Full-Stack",
        verifiedBadge: "End-to-End Platform",
        categories: ["cv", "fullstack"],
        featured: true,
        summary: "CNN visual inspection detecting fabric defects, classifying cotton/silk/wool materials, and attaching verified quality grades to marketplace listings.",
        problem: "Small textile manufacturers lack unified tooling that verifies cloth quality at upload time and surfaces trusted grades to buyers.",
        architecture: [
          "Image upload & preprocessing",
          "CNN defect & fiber classifier",
          "Quality grade badge engine",
          "Buyer-seller listing API",
          "Verified marketplace storefront"
        ],
        stack: ["PyTorch", "TensorFlow", "CNN", "OpenCV", "Web Platform"],
        metrics: [
          { label: "Fiber Classes", value: "Cotton / Silk / Wool" },
          { label: "Verification", value: "Automated Grade" },
          { label: "Delivery", value: "End-to-End" }
        ],
        github: null,
        playground: "demo.html#vision"
      },
      {
        id: "defect-detector",
        title: "VisionGuard Fabric Defect Detector",
        badge: "Computer Vision",
        verifiedBadge: "Sobel + Otsu + BFS",
        categories: ["cv"],
        featured: true,
        summary: "Automated textile inspection pipeline implementing 3x3 Sobel edge gradients, Otsu thresholding, BFS region clustering, and A/B/Reject grading.",
        problem: "Manual textile quality checks suffer from inspector fatigue, inconsistent defect thresholds, and poor bounding-box traceability.",
        architecture: [
          "Grayscale matrix normalization",
          "3x3 Sobel gradient magnitude",
          "Otsu global variance thresholding",
          "BFS connected-component boxes",
          "Defect-ratio Grade A/B/Reject classifier"
        ],
        stack: ["Python", "OpenCV", "Sobel", "Otsu", "BFS"],
        metrics: [
          { label: "Grading Tiers", value: "A / B / Reject" },
          { label: "Core Pipeline", value: "Pure Python + CV" },
          { label: "Localization", value: "Bounding Boxes" }
        ],
        github: REPO_TREE + "defect-detector",
        playground: "demo.html#vision"
      },
      {
        id: "mini-rag-search",
        title: "Mini RAG Hybrid Search Engine",
        badge: "GenAI & IR",
        verifiedBadge: "BM25 + RRF · Zero API",
        categories: ["genai"],
        featured: true,
        summary: "Zero-dependency hybrid retrieval combining Okapi BM25, TF-IDF cosine similarity, and Reciprocal Rank Fusion with P@K, MRR, and NDCG evaluation.",
        problem: "Pure lexical search misses conceptual phrasing while pure dense vectors add heavy inference dependencies and API cost.",
        architecture: [
          "Word-overlap text chunker",
          "Okapi BM25 lexical scorer",
          "TF-IDF cosine vector ranker",
          "Reciprocal Rank Fusion (RRF)",
          "Precision@K, MRR & NDCG@K evaluator"
        ],
        stack: ["Python", "BM25", "TF-IDF", "RRF", "IR Metrics"],
        metrics: [
          { label: "API Key Cost", value: "$0" },
          { label: "Fusion Mode", value: "BM25 + Cosine" },
          { label: "Eval Suite", value: "P@K / MRR / NDCG" }
        ],
        github: REPO_TREE + "mini-rag-search",
        playground: "demo.html#rag"
      },
      {
        id: "qubo-qaoa-lab",
        title: "Quantum QUBO & QAOA Lab",
        badge: "Quantum Optimization",
        verifiedBadge: "Exact / SA / QAOA",
        categories: ["quantum"],
        featured: true,
        summary: "Pure-Python combinatorial optimization lab comparing exact 2^n ground-state enumeration, Simulated Annealing, and 1-layer QAOA statevector simulation.",
        problem: "Evaluating Max-Cut and task-allocation QUBO formulations usually requires heavy cloud SDKs before validating small problem instances.",
        architecture: [
          "Graph / Cost to QUBO matrix builder",
          "Exact 2^n ground-state solver",
          "Simulated Annealing cooling schedule",
          "1-layer QAOA unitary statevector",
          "Approximation ratio comparator"
        ],
        stack: ["Python", "QUBO", "QAOA", "Simulated Annealing", "Linear Algebra"],
        metrics: [
          { label: "Solvers", value: "Exact / SA / QAOA" },
          { label: "Problem Types", value: "Max-Cut & Alloc" },
          { label: "Dependencies", value: "Zero External" }
        ],
        github: REPO_TREE + "qubo-qaoa-lab",
        playground: "demo.html#qubo"
      },
      {
        id: "quantum-circuit-simulator",
        title: "Quantum Circuit & Noise Simulator",
        badge: "Quantum Simulation",
        verifiedBadge: "Bell State + Noise",
        categories: ["quantum"],
        featured: true,
        summary: "From-scratch 2-qubit statevector simulator (H, X, Z, CNOT) paired with depolarizing and bit-flip noise channels measuring expectation <Z> shrinkage.",
        problem: "Understanding entanglement fidelity and hardware noise requires transparent statevector math rather than opaque black-box SDK outputs.",
        architecture: [
          "Complex statevector amplitude engine",
          "Single-qubit H / X / Z gate unitaries",
          "2-qubit CNOT Bell entanglement",
          "Depolarizing & Bit-Flip channels",
          "Expectation <Z> degradation benchmark"
        ],
        stack: ["Python", "Statevector", "Bell States", "Noise Channels", "Complex Math"],
        metrics: [
          { label: "Bell Prob", value: "50% |00⟩ / 50% |11⟩" },
          { label: "Noise Channels", value: "Depol + Bit-Flip" },
          { label: "Ideal <Z> (0.7)", value: "0.764842" }
        ],
        github: REPO_TREE + "quantum-circuit-simulator",
        playground: "demo.html#quantum"
      },
      {
        id: "vector-index",
        title: "Attention & Vector Index Lab",
        badge: "Transformers & Retrieval",
        verifiedBadge: "Recall@10 = 1.0 · 6.4x",
        categories: ["genai", "cv"],
        featured: true,
        summary: "Scaled dot-product Transformer attention from scratch combined with an int8 scalar-quantized vector index recovering 1.0 recall@10 at 6.4x lower memory.",
        problem: "Float64 embeddings consume heavy RAM at scale while Transformer attention internals are often treated as opaque library calls.",
        architecture: [
          "Scaled QK^T / sqrt(d) softmax attention",
          "Value-weighted context projection",
          "Exact float64 cosine search baseline",
          "Per-vector int8 scalar quantization",
          "Recall@K & memory byte benchmark"
        ],
        stack: ["Python", "Transformers", "Attention", "Int8 Quantization", "Cosine Search"],
        metrics: [
          { label: "Recall@10 (2k)", value: "1.00" },
          { label: "Memory Saved", value: "512KB → 80KB" },
          { label: "Compression", value: "6.4x Smaller" }
        ],
        github: REPO_TREE + "vector-index",
        playground: "demo.html#attention"
      },
      {
        id: "appsec-policy-gate",
        title: "AppSec Policy Gate & Secret Auditor",
        badge: "DevSecOps",
        verifiedBadge: "AST SAST + SARIF",
        categories: ["quantum", "resilience"],
        featured: true,
        summary: "Python AST SAST scanner (SEC001-SEC005), Shannon entropy secret detector, HTTP security header grader, and SARIF v2.1.0 CI reporter.",
        problem: "Static repositories need fast, zero-dependency CI gates to catch dangerous sinks, leaked tokens, and missing HTTP hardening headers.",
        architecture: [
          "Python AST call-graph walker",
          "Regex + Shannon entropy secret scan",
          "HTTP CSP/HSTS/XFO policy auditor",
          "Severity gate & exit-code policy",
          "SARIF v2.1.0 CI artifact output"
        ],
        stack: ["Python AST", "SAST", "Shannon Entropy", "SARIF", "Strict CSP"],
        metrics: [
          { label: "AST Rules", value: "SEC001–SEC005" },
          { label: "Secret Rules", value: "AWS / GH / Keys" },
          { label: "CI Integration", value: "SARIF v2.1.0" }
        ],
        github: REPO_TREE + "appsec-policy-gate",
        playground: "demo.html#appsec"
      },
      {
        id: "circuit-breaker",
        title: "Circuit Breaker & Rate Limiter",
        badge: "Resilience Systems",
        verifiedBadge: "346K/s · 9 Unit Tests",
        categories: ["resilience", "fullstack"],
        featured: true,
        summary: "Thread-safe sliding-window circuit breaker (CLOSED/OPEN/HALF_OPEN) paired with an O(1) monotonic Token Bucket rate limiter protecting downstream APIs.",
        problem: "Cascading downstream outages and unbounded burst traffic exhaust connection pools unless calls fail fast and throttle deterministically.",
        architecture: [
          "Bounded sliding-window failure tracker",
          "CLOSED → OPEN → HALF_OPEN probes",
          "Monotonic O(1) token bucket refill",
          "Injectable clock for deterministic tests",
          "Fallback & 429/503 status signaling"
        ],
        stack: ["Python", "Concurrency", "Sliding Window", "Token Bucket", "Pytest"],
        metrics: [
          { label: "Rejection Speed", value: "~346,000 / sec" },
          { label: "Unit Tests", value: "9 Passed (27 Repo)" },
          { label: "Time Complexity", value: "O(1) per call" }
        ],
        github: REPO_TREE + "circuit-breaker",
        playground: "demo.html#ratelimit"
      },
      {
        id: "agent-dag-runner",
        title: "Async Agent DAG Runner",
        badge: "Agentic Orchestration",
        verifiedBadge: "Cycle-Safe + Retries",
        categories: ["genai", "resilience"],
        featured: false,
        summary: "Deterministic directed acyclic workflow runner using graphlib topological waves, pre-flight cycle detection, bounded backoff retries, and per-step timeouts.",
        problem: "Multi-step AI agent pipelines fail unpredictably when dependent tasks execute out of order or lack explicit retry/timeout isolation.",
        architecture: [
          "graphlib topological cycle validator",
          "Asyncio parallel wave scheduler",
          "Exponential backoff retry guard",
          "Per-node timeout enforcement",
          "Structured JSON trace log"
        ],
        stack: ["Python", "Asyncio", "graphlib", "DAG", "Telemetry"],
        metrics: [
          { label: "Cycle Safety", value: "Pre-flight Check" },
          { label: "Execution", value: "Parallel Waves" },
          { label: "Resilience", value: "Retries + Timeout" }
        ],
        github: REPO_TREE + "agent-dag-runner",
        playground: "demo.html#ats-dag"
      },
      {
        id: "mlops-drift",
        title: "MLOps Drift & Telemetry Anomaly",
        badge: "MLOps & Observability",
        verifiedBadge: "PSI/KS · 1.49M/s",
        categories: ["resilience"],
        featured: false,
        summary: "Production ML drift gate (PSI, Kolmogorov-Smirnov, ECE rollback trigger) paired with an EWMA streaming anomaly detector and bounded RingBuffer.",
        problem: "Deployed models silently degrade under distribution shift while high-volume metric streams overflow memory without bounded backpressure.",
        architecture: [
          "Quantile PSI & 2-sample KS test",
          "Expected Calibration Error (ECE) audit",
          "Pass / Warn / Rollback policy gate",
          "Warmup-guarded EWMA spike detector",
          "Fixed-capacity RingBuffer (p50/p95/p99)"
        ],
        stack: ["Python", "PSI & KS", "Calibration ECE", "EWMA", "RingBuffer"],
        metrics: [
          { label: "Stream Speed", value: "~1.49M samples/s" },
          { label: "Drift Trigger", value: "PSI / KS > 0.2" },
          { label: "Memory", value: "O(1) Bounded" }
        ],
        github: REPO_TREE + "mlops-drift",
        playground: null
      },
      {
        id: "webhook-gateway",
        title: "Webhook HMAC Gateway",
        badge: "Zero-Trust Security",
        verifiedBadge: "HMAC-SHA256 + Replay",
        categories: ["quantum", "resilience"],
        featured: false,
        summary: "Zero-trust signed webhook verifier combining constant-time HMAC-SHA256 signatures, 300s timestamp window checks, bounded ReplayCache, and RBAC.",
        problem: "Webhook endpoints are vulnerable to forged payloads and replay attacks unless signatures, freshness, and delivery IDs are verified atomically.",
        architecture: [
          "Constant-time HMAC-SHA256 verify",
          "300s timestamp freshness window",
          "Expiring bounded ReplayCache",
          "Log-safe status reason codes",
          "Role-based access check (RBAC)"
        ],
        stack: ["Python", "HMAC-SHA256", "Replay Cache", "Zero-Trust", "RBAC"],
        metrics: [
          { label: "Compare Mode", value: "Constant-Time" },
          { label: "Replay Window", value: "300s Bounded" },
          { label: "Status Codes", value: "ok/replay/stale" }
        ],
        github: REPO_TREE + "webhook-gateway",
        playground: "demo.html#appsec"
      },
      {
        id: "neural-network-scratch",
        title: "ML & Neural Net From Scratch",
        badge: "Deep Learning Core",
        verifiedBadge: "Zero ML Libraries",
        categories: ["cv"],
        featured: false,
        summary: "Pure-Python implementations of gradient-descent Logistic Regression and a 2-2-1 backpropagation neural network solving non-linear XOR.",
        problem: "Relying solely on high-level frameworks obscures gradient flow, weight initialization, and loss convergence mechanics.",
        architecture: [
          "Sigmoid activation & derivative",
          "Forward pass matrix accumulation",
          "Chain-rule backpropagation delta",
          "Gradient descent weight updates",
          "XOR & classification verification"
        ],
        stack: ["Python", "Backpropagation", "Gradient Descent", "Math", "Zero Deps"],
        metrics: [
          { label: "XOR Epochs", value: "20,000" },
          { label: "Dependencies", value: "Pure Python" },
          { label: "Models", value: "LogReg + MLP" }
        ],
        github: REPO_TREE + "neural-network-scratch",
        playground: null
      },
      {
        id: "ai-resume-analyzer",
        title: "SmartATS AI Resume Analyzer",
        badge: "NLP & Hiring Tech",
        verifiedBadge: "Boundary-Safe NLP",
        categories: ["genai", "fullstack"],
        featured: false,
        summary: "Structured Resume vs Job Description analyzer extracting matched skills, missing gaps, and weighted compatibility percentages with strict token boundaries.",
        problem: "Naive substring matching falsely equates unrelated tokens like JavaScript and Java while hiding concrete skill gaps.",
        architecture: [
          "Text normalizer & boundary tokenizer",
          "Curated multi-domain skill taxonomy",
          "JD intersection & gap diffing",
          "JSON report & pytest verification"
        ],
        stack: ["Python", "Regex", "NLP", "JSON CLI", "Pytest"],
        metrics: [
          { label: "False Match", value: "JS ≠ Java Guard" },
          { label: "Output", value: "Match % + Gaps" },
          { label: "Test Suite", value: "Automated" }
        ],
        github: REPO_TREE + "ai-resume-analyzer",
        playground: "demo.html#ats-dag"
      },
      {
        id: "air-canvas",
        title: "Air Canvas Touchless Drawing",
        badge: "Real-Time CV",
        verifiedBadge: "21 Hand Landmarks",
        categories: ["cv"],
        featured: false,
        summary: "Real-time virtual drawing studio using OpenCV frame pipelines and MediaPipe 21-point hand-landmark gesture state transitions.",
        problem: "Touchless whiteboard interaction requires low-latency fingertip localization and clear draw-vs-hover gesture separation.",
        architecture: [
          "Webcam BGR-to-RGB frame capture",
          "MediaPipe 21-landmark detection",
          "Index/middle finger gesture state",
          "Persistent OpenCV canvas overlay"
        ],
        stack: ["OpenCV", "MediaPipe", "Python", "Computer Vision"],
        metrics: [
          { label: "Tracking", value: "21 Landmarks" },
          { label: "Mode", value: "Real-Time Video" },
          { label: "Input", value: "Touchless Gesture" }
        ],
        github: null,
        playground: null
      },
      {
        id: "ziptrrip-todo",
        title: "Ziptrrip Full-Stack Todo Platform",
        badge: "Full-Stack Web",
        verifiedBadge: "SQLite WAL · 7 Tests",
        categories: ["fullstack"],
        featured: false,
        summary: "Upgraded React and Node 24 Express platform with native SQLite WAL persistence, mass-assignment input allowlists, security headers, rate limiting, and search/priority analytics.",
        problem: "Teams need responsive task tracking backed by durable persistence, strict validation against mass-assignment bugs, and predictable REST workflows.",
        architecture: [
          "Modular React helpers & state UI",
          "Express REST router + allowlist validator",
          "Node 24 node:sqlite WAL + JSON migration",
          "Sliding-window rate limiter & node:test suite"
        ],
        stack: ["React", "Node.js 24", "Express", "SQLite WAL", "REST API"],
        metrics: [
          { label: "Backend Tests", value: "7 / 7 Passed" },
          { label: "Persistence", value: "SQLite WAL Mode" },
          { label: "Repo", value: "Public GitHub" }
        ],
        github: "https://github.com/madicherla-kanthi-kiran/Ziptrrip-Todo-Application",
        playground: null
      },
      {
        id: "rag-search-engine",
        title: "RAG Search Engine (Standalone Package)",
        badge: "GenAI & IR",
        verifiedBadge: "23/23 Pytest · 678 q/s",
        categories: ["genai"],
        featured: false,
        summary: "Standalone Python + NumPy hybrid retrieval library pairing TF-IDF cosine, hashed dense embeddings, RRF fusion, LRU+TTL QueryCache, HTTP REST API, and Docker deployment.",
        problem: "Search pipelines need reproducible retrieval evaluation (MRR & recall@K), bounded query caching, and zero-key hybrid scoring.",
        architecture: [
          "Sentence/word boundary overlap chunker",
          "Sublinear TF-IDF sparse cosine retriever",
          "512-dim signed dense vector scanner",
          "LRU + TTL QueryCache & HTTP REST server"
        ],
        stack: ["Python", "NumPy", "RRF Fusion", "LRU Cache", "Docker", "Pytest"],
        metrics: [
          { label: "Test Suite", value: "23 / 23 Passed" },
          { label: "Throughput", value: "678 queries / sec" },
          { label: "MRR Score", value: "1.00 (Labelled)" }
        ],
        github: "https://github.com/madicherla-kanthi-kiran/rag-search-engine",
        playground: "demo.html#rag"
      },
      {
        id: "ai-agent-orchestrator",
        title: "AI Agent Orchestrator & Safety Gate",
        badge: "Agents & Resilience",
        verifiedBadge: "14/14 Pytest · 82k goals/s",
        categories: ["genai", "resilience"],
        featured: false,
        summary: "Planner -> Decider -> SafetyGate -> Executor orchestrator with ProviderRouter exponential cooldown fallback, max_steps budget guard, retries, dry-run preview, and audit telemetry.",
        problem: "Autonomous agents require pre-execution safety checks, step budgets, transient retries, and resilient provider failover before running side-effecting tools.",
        architecture: [
          "Planner & local safe/risky/blocked Decider",
          "SafetyGate confirmation & dry-run harness",
          "ProviderRouter exponential cooldown fallback",
          "Execution budget cap & JSON audit telemetry"
        ],
        stack: ["Python", "Safety Gate", "Provider Fallback", "Docker", "Pytest"],
        metrics: [
          { label: "Test Suite", value: "14 / 14 Passed" },
          { label: "Throughput", value: "82k+ goals / sec" },
          { label: "Guards", value: "Budget + Retries" }
        ],
        github: "https://github.com/madicherla-kanthi-kiran/ai-agent-orchestrator",
        playground: "demo.html#ats-dag"
      },
      {
        id: "notes-excel-suite",
        title: "Notes REST API & Excel Cleaner",
        badge: "Backend & Automation",
        verifiedBadge: "Stdlib HTTP + Pandas",
        categories: ["fullstack"],
        featured: false,
        summary: "Thread-safe Python stdlib HTTP Notes REST microservice paired with an automated CSV/Excel deduplication, column normalization, and audit CLI.",
        problem: "Operational spreadsheets and lightweight note stores need auditable, zero-bloat Python services with deterministic validation.",
        architecture: [
          "Thread-safe NotesStore & HTTPServer",
          "Column snake_case normalization",
          "Deduplication & whitespace trim",
          "JSON missing-value audit report"
        ],
        stack: ["Python", "HTTPServer", "Pandas", "REST JSON", "CSV/XLSX"],
        metrics: [
          { label: "Notes API", value: "Zero External Deps" },
          { label: "Cleaner", value: "Auto Audit JSON" },
          { label: "Formats", value: "CSV & Excel" }
        ],
        github: REPO_TREE + "notes-api",
        playground: null
      },
      {
        id: "quantum-optimizer-lab",
        title: "Quantum Optimizer Lab (QUBO, MaxCut, Grover, VQE)",
        badge: "Quantum & Math",
        verifiedBadge: "29/29 Pytest · Exact + SA",
        categories: ["quantum"],
        featured: false,
        summary: "Dependency-free Python 3.10+ suite verifying QUBO simulated annealing against exact brute-force search, MaxCut-to-QUBO reduction, exact iteration Grover search, and Ry+CNOT VQE sweeps.",
        problem: "Heuristic combinatorial solvers and circuit approximations often drift from exact optimums without calibrated small-instance ground-truth verification.",
        architecture: [
          "O(n) bit-flip delta QUBO & SA annealer",
          "Weighted MaxCut-to-QUBO energy reduction",
          "Statevector simulator (<= 20 qubits) + exact Grover",
          "Coordinate grid-sweep Ry + CNOT VQE optimizer"
        ],
        stack: ["Python", "QUBO", "MaxCut", "Grover", "VQE", "Pytest"],
        metrics: [
          { label: "Test Suite", value: "29 / 29 Passed" },
          { label: "Annealer Rate", value: "50k+ proposals/s" },
          { label: "12-Qubit Grover", value: "0.9999 Success" }
        ],
        github: "https://github.com/madicherla-kanthi-kiran/quantum-optimizer-lab",
        playground: "demo.html#qubo"
      },
      {
        id: "mlops-drift-gate",
        title: "MLOps Drift Gate & Model Promotion Registry",
        badge: "MLOps & Governance",
        verifiedBadge: "29 Tests · PSI / KS / JS",
        categories: ["resilience", "fullstack"],
        featured: false,
        summary: "Pure-Python data-drift detection and model promotion gate enforcing reference-quantile PSI, two-sample KS statistics, Jensen-Shannon divergence, atomic JSON registry, and HTTP API.",
        problem: "Shipping models solely on offline validation metrics fails in production when live feature distributions shift away from reference training quantiles.",
        architecture: [
          "Reference-quantile PSI, KS & JS drift engine",
          "Multi-rule metric & drift promotion gate (exit 2)",
          "Atomic temp-rename JSON registry & audit log",
          "Stdlib HTTP service (/health, /models, /evaluate)"
        ],
        stack: ["Python", "PSI / KS", "Model Registry", "HTTP API", "CI Gate"],
        metrics: [
          { label: "Test Suite", value: "29 Tests (CI Green)" },
          { label: "Runtime Deps", value: "Zero (Pure Stdlib)" },
          { label: "Safety", value: "Audited Rejections" }
        ],
        github: "https://github.com/madicherla-kanthi-kiran/mlops-drift-gate",
        playground: "demo.html#drift"
      },
      {
        id: "cloud-native-platform",
        title: "Cloud-Native Platform (K8s, Helm, Terraform & FastAPI)",
        badge: "Cloud & DevOps",
        verifiedBadge: "12 Tests · Helm + Terraform",
        categories: ["fullstack", "resilience"],
        featured: false,
        summary: "Production-packaged FastAPI platform shipping separate liveness/readiness probes, Prometheus /metrics, Docker Compose PostgreSQL+Redis, Kubernetes HPA/PDB manifests, Helm chart, and AWS Terraform.",
        problem: "Production microservices require cleanly isolated liveness vs readiness checks, read-only non-root containers, autoscaling bounds, and declarative IaC.",
        architecture: [
          "FastAPI /health, /ready & Prometheus /metrics",
          "Docker Compose (PostgreSQL migrations + Redis)",
          "Kubernetes HPA (3-12 pods), PDB & non-root",
          "Parameterized Helm chart & AWS RDS Terraform"
        ],
        stack: ["FastAPI", "Kubernetes", "Helm", "Terraform", "Docker", "PostgreSQL"],
        metrics: [
          { label: "Suite + Manifests", value: "12 Tests + 13 YAML" },
          { label: "Non-Root UID", value: "10001 + ReadOnly FS" },
          { label: "Helm / TF", value: "Lint & Fmt Clean" }
        ],
        github: "https://github.com/madicherla-kanthi-kiran/cloud-native-platform",
        playground: "demo.html#cloud"
      }
    ],

    skillCategories: [
      { id: "all", label: "All" },
      { id: "cv", label: "AI / ML & Vision" },
      { id: "genai", label: "GenAI & Agents" },
      { id: "fullstack", label: "Full-Stack & APIs" },
      { id: "quantum", label: "Quantum & Math" },
      { id: "devsecops", label: "DevSecOps & Cloud" },
      { id: "tools", label: "Tools & Testing" }
    ],

    skillGroups: [
      {
        id: "skill-cv",
        category: "cv",
        title: "AI / ML & Computer Vision",
        subtitle: "Supervised learning, CNN inspection, medical imaging pipelines, and classical edge geometry.",
        bars: [
          { name: "Python & Scientific Stack", pct: 92 },
          { name: "Computer Vision (OpenCV / YOLO)", pct: 88 },
          { name: "Deep Learning (PyTorch / TensorFlow)", pct: 85 }
        ],
        chips: ["PyTorch", "TensorFlow", "OpenCV", "YOLO", "Inception V3", "MediaPipe", "Scikit-learn", "SMOTE", "Sobel & Otsu"]
      },
      {
        id: "skill-genai",
        category: "genai",
        title: "GenAI, RAG & Agent Systems",
        subtitle: "Hybrid lexical-vector retrieval, RRF ranking, Transformer attention, MCP tool bridges, and DAG orchestration.",
        bars: [
          { name: "Hybrid RAG & IR Evaluation", pct: 86 },
          { name: "Prompt & Agent Workflow Design", pct: 84 },
          { name: "MCP & Tool Orchestration", pct: 82 }
        ],
        chips: ["RAG", "Okapi BM25", "TF-IDF Cosine", "RRF Fusion", "MCP Protocol", "Agent DAGs", "Int8 Vector Index", "Oracle OCI AI"]
      },
      {
        id: "skill-fullstack",
        category: "fullstack",
        title: "Full-Stack Web & Systems",
        subtitle: "Responsive frontends, resilient REST APIs, circuit breakers, rate limiters, and 250+ DSA solutions.",
        bars: [
          { name: "React / Next.js / TypeScript", pct: 84 },
          { name: "Node.js / Express / Python APIs", pct: 84 },
          { name: "DSA & Problem Solving (250+)", pct: 86 }
        ],
        chips: ["Java", "C++", "TypeScript", "JavaScript", "React", "Next.js", "Node.js", "Express", "MongoDB", "SQL"]
      },
      {
        id: "skill-quantum",
        category: "quantum",
        title: "Quantum Computing & Optimization",
        subtitle: "Statevector gate circuits, depolarizing/bit-flip noise models, QUBO Max-Cut, Simulated Annealing, and QAOA.",
        bars: [
          { name: "QUBO Formulation & Max-Cut", pct: 78 },
          { name: "Simulated Annealing & Heuristics", pct: 80 },
          { name: "Quantum Gates, Noise & QAOA", pct: 76 }
        ],
        chips: ["QUBO", "QAOA", "Bell States", "Noise Channels", "Simulated Annealing", "WISER BQPhy", "Linear Algebra"]
      },
      {
        id: "skill-devsecops",
        category: "devsecops",
        title: "DevSecOps, AppSec & Resilience",
        subtitle: "Strict CSP hardening, AST SAST analysis, HMAC replay prevention, MLOps drift gates, and CI/CD pipelines.",
        bars: [
          { name: "AppSec & Strict CSP Hardening", pct: 85 },
          { name: "SAST, HMAC & Entropy Gates", pct: 83 },
          { name: "Circuit Breakers & MLOps Drift", pct: 82 }
        ],
        chips: ["Strict CSP", "HSTS", "Python AST SAST", "SARIF v2.1.0", "HMAC-SHA256", "PSI / KS Drift", "Circuit Breaker", "Docker Basics"]
      },
      {
        id: "skill-tools",
        category: "tools",
        title: "Engineering Tools & Verification",
        subtitle: "Automated regression testing, deterministic clock injection, data hygiene pipelines, and reproducible Git CI.",
        bars: [
          { name: "Pytest & Automated Verification", pct: 88 },
          { name: "Git / GitHub Actions CI", pct: 85 },
          { name: "Pandas / Data Cleaning CLI", pct: 84 }
        ],
        chips: ["Git", "GitHub Actions", "Pytest", "Pandas", "CLI Tooling", "Vercel", "Lighthouse / A11y", "JSON / SARIF"]
      }
    ],

    certificates: [
      {
        file: "quantum-certificate.jpg",
        title: "Quantum Fundamentals 2025–2026",
        issuer: "Amaravati Quantum Valley · Qubitech · WISER",
        code: "QTM-2026"
      },
      {
        file: "igl-certificate.jpg",
        title: "IGL Participation Certificate",
        issuer: "IGL",
        code: "IGL-CERT"
      },
      {
        file: "certificate-3.jpg",
        title: "Wix Academy — Optimization",
        issuer: "Classical + AI + Quantum",
        code: "WIX-OPT"
      },
      {
        file: "certificate-4.jpg",
        title: "Entrepreneurship Development",
        issuer: "Five-Day Programme",
        code: "EDP-5D"
      },
      {
        file: "certificate-5.jpg",
        title: "WISER Insider — BQPhy",
        issuer: "Optimization Solver · 2026",
        code: "BQPHY-26"
      },
      {
        file: "certificate-6.jpg",
        title: "Hashgraph Developer Course",
        issuer: "The Hashgraph Association · 2026",
        code: "HBAR-DEV"
      },
      {
        file: "certificate-7.jpg",
        title: "CSI VIT-AP — Web Development",
        issuer: "2022–2023",
        code: "CSI-WEB"
      },
      {
        file: "certificate-8.jpg",
        title: "Oracle OCI AI Foundations",
        issuer: "Oracle University · 2026",
        code: "OCI-AI-26"
      },
      {
        file: "certificate-9.jpg",
        title: "Email Advantage — Next Nexus",
        issuer: "VIT-AP · 2024",
        code: "NEXUS-24"
      }
    ],

    playgrounds: [
      {
        id: "rag",
        label: "1. Hybrid RAG Search",
        short: "BM25 + TF-IDF + RRF Lab",
        description: "Live lexical + vector retrieval with tunable RRF alpha weighting, empty-corpus guard, and term highlighting.",
        source: REPO_TREE + "mini-rag-search"
      },
      {
        id: "vision",
        label: "2. VisionGuard CV",
        short: "Sobel Defect Inspector",
        description: "Synthetic 128x128 textile frames with 3x3 Sobel edge detection, BFS bounding boxes, and Grade A/B/Reject verdict.",
        source: REPO_TREE + "defect-detector"
      },
      {
        id: "quantum",
        label: "3. Quantum Bell & Noise",
        short: "Gates & Noise Channels",
        description: "Interactive 2-qubit H/X/Z/CNOT gate toggles with Depolarizing and Bit-Flip noise sliders and Bell fidelity.",
        source: REPO_TREE + "quantum-circuit-simulator"
      },
      {
        id: "qubo",
        label: "4. Quantum QUBO",
        short: "Max-Cut & Annealing Lab",
        description: "Interactive 5-node SVG graph comparing exact 2^5 ground state vs Simulated Annealing convergence curve.",
        source: REPO_TREE + "qubo-qaoa-lab"
      },
      {
        id: "appsec",
        label: "5. AppSec Auditor",
        short: "SAST, Entropy & Header Gate",
        description: "Client-side Shannon entropy & NIST 800-63B scorer plus AST SAST and strict CSP header policy auditor.",
        source: REPO_TREE + "appsec-policy-gate"
      },
      {
        id: "ratelimit",
        label: "6. Rate Limiter & Breaker",
        short: "Token Bucket + Circuit Breaker",
        description: "Monotonic Token Bucket burst simulator paired with a CLOSED/OPEN/HALF_OPEN sliding-window Circuit Breaker.",
        source: REPO_TREE + "circuit-breaker"
      },
      {
        id: "ats-dag",
        label: "7. SmartATS & DAG",
        short: "Skill Matcher & DAG Runner",
        description: "Word-boundary resume vs JD matcher (JavaScript != Java) alongside a wave-based topological DAG animator.",
        source: REPO_TREE + "agent-dag-runner"
      },
      {
        id: "attention",
        label: "8. Attention & Vector Index",
        short: "Softmax Heatmap & Int8 Recall",
        description: "Interactive scaled dot-product attention heatmap paired with live float64 vs int8 quantized cosine recall@K.",
        source: REPO_TREE + "vector-index"
      },
      {
        id: "drift",
        label: "9. MLOps Drift Gate",
        short: "PSI, KS & Rollback Audit",
        description: "Reference-quantile Population Stability Index (PSI), two-sample KS shift, and model promotion gate verifier.",
        source: "https://github.com/madicherla-kanthi-kiran/mlops-drift-gate"
      },
      {
        id: "cloud",
        label: "10. Cloud-Native K8s HPA",
        short: "Autoscaler & Probe Simulator",
        description: "Simulates RPS load scaling (3-12 HPA replicas), separate /health liveness vs /ready readiness, and PDB guarantees.",
        source: "https://github.com/madicherla-kanthi-kiran/cloud-native-platform"
      }
    ]
  };
})();
