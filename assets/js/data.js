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
        id: "honeywell-eco",
        title: "Eco-Loop Building Agents (Honeywell ECO)",
        badge: "MCP + Simulation",
        verifiedBadge: "47/47 Tests · 19% Saved",
        categories: ["genai", "resilience"],
        featured: true,
        summary: "EnergyPlus thermal simulation paired with Model Context Protocol (MCP) agents to optimize HVAC scheduling and cut building energy demand by 19%.",
        problem: "Static HVAC setpoints waste substantial commercial building energy across shifting occupancy and thermal load windows.",
        architecture: [
          "EnergyPlus thermal simulation bridge",
          "MCP tool & telemetry server",
          "Multi-agent setpoint optimizer",
          "Comfort constraint verifier",
          "Automated pytest regression suite"
        ],
        stack: ["Python", "EnergyPlus", "MCP", "AI Agents", "Pytest"],
        metrics: [
          { label: "Energy Saving", value: "19%" },
          { label: "Test Suite", value: "37 / 37 Passed" },
          { label: "Protocol", value: "MCP + Simulation" }
        ],
        github: "https://github.com/madicherla-kanthi-kiran/Honeywell_ECO",
        playground: null
      },
      {
        id: "lung-cancer",
        title: "Early Lung Cancer Detection",
        badge: "Medical Imaging",
        verifiedBadge: "Methods Project · SMOTE",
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
          { label: "Approach", value: "Inception V3 + RF" },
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
        verifiedBadge: "React + Express CRUD",
        categories: ["fullstack"],
        featured: false,
        summary: "React and Node.js/Express task management platform with structured REST APIs, client-side routing, and persistent CRUD workflows.",
        problem: "Teams need responsive task tracking backed by clean REST endpoints, predictable state transitions, and modular UI components.",
        architecture: [
          "React component & state layer",
          "Express REST router & validation",
          "CRUD persistence workflow",
          "Error & loading state feedback"
        ],
        stack: ["React", "Node.js", "Express", "REST API", "JavaScript"],
        metrics: [
          { label: "Architecture", value: "React + Express" },
          { label: "Operations", value: "Full CRUD" },
          { label: "Repo", value: "Public GitHub" }
        ],
        github: "https://github.com/madicherla-kanthi-kiran/Ziptrrip-Todo-Application",
        playground: null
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
        id: "ai-agent-orchestrator",
        title: "AI Agent Orchestrator",
        badge: "Agents & Safety",
        verifiedBadge: "115 Tests · Standalone Repo",
        categories: ["genai", "resilience"],
        featured: false,
        summary: "Dependency-free Python agent framework: planner, tool router, guardrails, human approval gate and tamper-evident audit log.",
        problem: "Standalone flagship repository with its own README, architecture notes, CI and automated test suite.",
        architecture: ["Standalone repository", "Documented architecture in README", "CI workflow", "Automated test suite (132 tests)"],
        stack: ["Python", "Planner", "Guardrails", "Audit Log"],
        metrics: [{ label: "Test Suite", value: "132 tests" }, { label: "Repository", value: "Standalone" }],
        github: "https://github.com/madicherla-kanthi-kiran/ai-agent-orchestrator",
        playground: null
      },
      {
        id: "rag-search-engine",
        title: "RAG Search Engine",
        badge: "Hybrid Retrieval",
        verifiedBadge: "32 Tests · Standalone Repo",
        categories: ["genai"],
        featured: false,
        summary: "Hybrid document search in Python + NumPy: overlapping chunking, TF-IDF, dense vector index, reciprocal rank fusion and recall@k evaluation.",
        problem: "Standalone flagship repository with its own README, architecture notes, CI and automated test suite.",
        architecture: ["Standalone repository", "Documented architecture in README", "CI workflow", "Automated test suite (46 tests)"],
        stack: ["Python", "NumPy", "TF-IDF", "RRF"],
        metrics: [{ label: "Test Suite", value: "46 tests" }, { label: "Repository", value: "Standalone" }],
        github: "https://github.com/madicherla-kanthi-kiran/rag-search-engine",
        playground: null
      },
      {
        id: "cloud-native-platform",
        title: "Cloud-Native Platform",
        badge: "Cloud & DevOps",
        verifiedBadge: "20 Tests · Standalone Repo",
        categories: ["fullstack", "resilience"],
        featured: false,
        summary: "FastAPI service packaged for production: Docker, PostgreSQL, Redis, Kubernetes manifests, Helm chart, Terraform, migrations and Prometheus-style metrics.",
        problem: "Standalone flagship repository with its own README, architecture notes, CI and automated test suite.",
        architecture: ["Standalone repository", "Documented architecture in README", "CI workflow", "Automated test suite (33 tests)"],
        stack: ["FastAPI", "Docker", "Kubernetes", "Helm", "Terraform"],
        metrics: [{ label: "Test Suite", value: "33 tests" }, { label: "Repository", value: "Standalone" }],
        github: "https://github.com/madicherla-kanthi-kiran/cloud-native-platform",
        playground: null
      },
      {
        id: "mlops-drift-gate",
        title: "MLOps Drift Gate",
        badge: "MLOps",
        verifiedBadge: "37 Tests · Standalone Repo",
        categories: ["resilience"],
        featured: false,
        summary: "Pure-Python drift detection (PSI, KS, Jensen-Shannon) with a model promotion gate that checks metrics, champion comparison and live-data drift.",
        problem: "Standalone flagship repository with its own README, architecture notes, CI and automated test suite.",
        architecture: ["Standalone repository", "Documented architecture in README", "CI workflow", "Automated test suite (37 tests)"],
        stack: ["Python", "PSI / KS", "Model Registry", "Promotion Gate"],
        metrics: [{ label: "Test Suite", value: "37 tests" }, { label: "Repository", value: "Standalone" }],
        github: "https://github.com/madicherla-kanthi-kiran/mlops-drift-gate",
        playground: null
      },
      {
        id: "quantum-optimizer-lab",
        title: "Quantum Optimizer Lab",
        badge: "Quantum",
        verifiedBadge: "35 Tests · Standalone Repo",
        categories: ["quantum"],
        featured: false,
        summary: "Dependency-free QUBO solving by simulated annealing checked against brute force, MaxCut mapping, Grover search and a VQE parameter sweep.",
        problem: "Standalone flagship repository with its own README, architecture notes, CI and automated test suite.",
        architecture: ["Standalone repository", "Documented architecture in README", "CI workflow", "Automated test suite (35 tests)"],
        stack: ["Python", "QUBO", "MaxCut", "Grover", "VQE"],
        metrics: [{ label: "Test Suite", value: "35 tests" }, { label: "Repository", value: "Standalone" }],
        github: "https://github.com/madicherla-kanthi-kiran/quantum-optimizer-lab",
        playground: null
      },
      {
        id: "nexus-ai-workspace",
        title: "Nexus AI Workspace",
        badge: "Hybrid RAG SaaS",
        verifiedBadge: "9 Tests · Standalone Repo",
        categories: ["genai", "fullstack"],
        featured: false,
        summary: "Multi-tenant hybrid RAG workspace: BM25 + hashed vectors + RRF, SSE streaming with grounded citations, 4-tier RBAC and hashed API keys.",
        problem: "Standalone flagship repository with its own README, architecture notes, CI and automated test suite.",
        architecture: ["Standalone repository", "Documented architecture in README", "CI workflow", "Automated test suite (9 tests)"],
        stack: ["FastAPI", "React 18", "TypeScript", "SSE", "RBAC"],
        metrics: [{ label: "Test Suite", value: "9 tests" }, { label: "Repository", value: "Standalone" }],
        github: "https://github.com/madicherla-kanthi-kiran/nexus-ai-workspace",
        playground: null
      },
      {
        id: "visionforge-inspection",
        title: "VisionForge Inspection",
        badge: "Computer Vision",
        verifiedBadge: "7 Tests · Standalone Repo",
        categories: ["cv", "fullstack"],
        featured: false,
        summary: "Industrial optical inspection platform: four pure-NumPy detectors, ensemble consensus, bounding-box localisation and quantitative QC metrics.",
        problem: "Standalone flagship repository with its own README, architecture notes, CI and automated test suite.",
        architecture: ["Standalone repository", "Documented architecture in README", "CI workflow", "Automated test suite (7 tests)"],
        stack: ["FastAPI", "NumPy", "Pillow", "React 18", "TypeScript"],
        metrics: [{ label: "Test Suite", value: "7 tests" }, { label: "Repository", value: "Standalone" }],
        github: "https://github.com/madicherla-kanthi-kiran/visionforge-inspection",
        playground: null
      },
      {
        id: "devflow-platform",
        title: "DevFlow Platform",
        badge: "Realtime Full-Stack",
        verifiedBadge: "32 Tests · Standalone Repo",
        categories: ["fullstack", "resilience"],
        featured: false,
        summary: "Real-time engineering collaboration platform: FastAPI + WebSocket Kanban sync, live presence, subtask checklists, RBAC, sprint velocity analytics, and dependency scheduling with critical-path and Monte Carlo forecasts.",
        problem: "Standalone flagship repository with its own README, architecture notes, CI and automated test suite.",
        architecture: ["Standalone repository", "Documented architecture in README", "CI workflow", "Automated test suite (32 tests)"],
        stack: ["FastAPI", "WebSockets", "React 18", "TypeScript", "RBAC"],
        metrics: [{ label: "Test Suite", value: "32 tests" }, { label: "Repository", value: "Standalone" }],
        github: "https://github.com/madicherla-kanthi-kiran/devflow-platform",
        playground: null
      },
      {
        id: "career-intelligence",
        title: "Career Intelligence",
        badge: "Career Automation",
        verifiedBadge: "11 Tests · Standalone Repo",
        categories: ["tools"],
        featured: false,
        summary: "Local read-only dashboard and ranked next-action engine for applications, assessments and deadlines, with personal data kept out of version control.",
        problem: "Standalone flagship repository with its own README, architecture notes and automated test suite.",
        architecture: ["Standalone repository", "Documented architecture in README", "CI workflow", "Automated test suite (16 tests)"],
        stack: ["Python stdlib", "Dashboard", "Automation", "Privacy"],
        metrics: [{ label: "Test Suite", value: "16 tests" }, { label: "Repository", value: "Standalone" }],
        github: "https://github.com/madicherla-kanthi-kiran/career-intelligence",
        playground: null
      },
      {
        id: "trending-lab-2026",
        title: "Trending Lab 2026",
        badge: "MCP / Edge AI / RAG",
        verifiedBadge: "19 Tests · Standalone Repo",
        categories: ["genai", "devsecops"],
        featured: false,
        summary: "Six stdlib mini-systems: MCP-style tool calling, agentic RAG evaluation, edge vision profiling, Kubernetes risk scanning, data quality/drift, and quantum-classical hybrid.",
        problem: "Standalone flagship repository with its own README, architecture notes, CI and automated test suite.",
        architecture: ["Standalone repository", "Documented architecture in README", "CI workflow", "Automated test suite (25 tests)"],
        stack: ["Python stdlib", "MCP", "RAG Evaluation", "Kubernetes", "Quantum"],
        metrics: [{ label: "Test Suite", value: "25 tests" }, { label: "Repository", value: "Standalone" }],
        github: "https://github.com/madicherla-kanthi-kiran/trending-lab-2026",
        playground: null
      },
      {
        id: "elite-agent-lab",
        title: "Elite Agent Lab",
        badge: "Elite Agent Lab",
        verifiedBadge: "22 Tests · Standalone Repo",
        categories: ["genai"],
        featured: false,
        summary: "Planner/executor/critic orchestration with budgets and loop detection, RAG retrieval evaluation (recall@k, MRR, nDCG), episodic memory and guardrails. Standard library only, deterministic.",
        problem: "Standalone flagship repository with its own README, architecture notes and automated test suite.",
        architecture: ["Standalone repository", "Documented architecture in README", "Automated test suite (28 tests)"],
        stack: ["Python stdlib", "AI Agents", "RAG Evaluation", "Guardrails"],
        metrics: [{ label: "Test Suite", value: "28 tests" }, { label: "Repository", value: "Standalone" }],
        github: "https://github.com/madicherla-kanthi-kiran/elite-agent-lab",
        playground: null
      },
      {
        id: "multi-cloud-lab",
        title: "Multi-Cloud Lab",
        badge: "Multi-Cloud",
        verifiedBadge: "32 Tests · Standalone Repo",
        categories: ["devsecops"],
        featured: false,
        summary: "AWS, Azure and GCP compared side by side: 24-service catalog, architecture planner with cost/risk and lock-in notes, and Terraform + Kubernetes concept templates. Local only, no credentials.",
        problem: "Standalone flagship repository with its own README, architecture notes and automated test suite.",
        architecture: ["Standalone repository", "Documented architecture in README", "Automated test suite (38 tests)"],
        stack: ["Python stdlib", "AWS", "Azure", "GCP", "Terraform", "Kubernetes"],
        metrics: [{ label: "Test Suite", value: "38 tests" }, { label: "Repository", value: "Standalone" }],
        github: "https://github.com/madicherla-kanthi-kiran/multi-cloud-lab",
        playground: null
      },
      {
        id: "cicd-lab",
        title: "CI/CD Lab",
        badge: "CI/CD",
        verifiedBadge: "52 Tests · Standalone Repo",
        categories: ["devsecops"],
        featured: false,
        summary: "Eight-stage pipeline simulator, GitHub Actions workflow generator/validator, Docker/Kubernetes/Terraform/ArgoCD concept manifests, quality gates, rollback planning and DORA-style delivery metrics. Local only, no credentials.",
        problem: "Standalone flagship repository with its own README, architecture notes and automated test suite.",
        architecture: ["Standalone repository", "Documented architecture in README", "Automated test suite (52 tests)"],
        stack: ["Python stdlib", "GitHub Actions", "Docker", "Kubernetes", "Terraform", "ArgoCD"],
        metrics: [{ label: "Test Suite", value: "52 tests" }, { label: "Repository", value: "Standalone" }],
        github: "https://github.com/madicherla-kanthi-kiran/cicd-lab",
        playground: null
      },
      {
        id: "dsa-practice",
        title: "DSA Practice",
        badge: "DSA Practice",
        verifiedBadge: "60 Tests · Standalone Repo",
        categories: ["tools"],
        featured: false,
        summary: "Tested data-structures and algorithms practice organised by pattern: 60 problems in Python across arrays, strings, hash maps, two pointers, sliding window, stack, binary search, trees, graphs, DP, heap and linked list, with 12 also in C++.",
        problem: "Standalone flagship repository with its own README, architecture notes, CI and automated test suite.",
        architecture: ["Standalone repository", "Documented architecture in README", "CI workflow", "Automated test suite (60 tests)"],
        stack: ["Python", "C++", "Data Structures", "Algorithms"],
        metrics: [{ label: "Test Suite", value: "60 tests" }, { label: "Repository", value: "Standalone" }],
        github: "https://github.com/madicherla-kanthi-kiran/dsa-practice",
        playground: null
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
        subtitle: "Responsive frontends, resilient REST APIs, circuit breakers, rate limiters, and tested DSA practice.",
        bars: [
          { name: "React / Next.js / TypeScript", pct: 84 },
          { name: "Node.js / Express / Python APIs", pct: 84 },
          { name: "DSA & Problem Solving (60 tested problems)", pct: 86 }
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
        title: "WISER Summer Program 2026 — Optimization",
        issuer: "WISER · Classical + AI + Quantum",
        code: "WISER-OPT"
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
        short: "PSI + KS Promotion Gate",
        description: "Distribution-shift simulator with reference-quantile PSI bins, two-sample KS statistics, and a promote/investigate/block gate verdict.",
        source: "https://github.com/madicherla-kanthi-kiran/mlops-drift-gate"
      },
      {
        id: "cloud",
        label: "10. Cloud-Native K8s HPA",
        short: "Autoscaler + Probes Simulator",
        description: "HPA replica scaling (3-12 pods, 65% CPU target) with isolated liveness/readiness probe behavior during a database brownout.",
        source: "https://github.com/madicherla-kanthi-kiran/cloud-native-platform"
      }
    ]
  };
})();
