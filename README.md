# IBM Research Companion
### Problem Statement #7: Autonomous Multi-Agent Research Companion & Literature Provenance Engine

> **Zero-Hallucination Academic Intelligence** built on **IBM watsonx Orchestrate SaaS**, **IBM Granite (`watsonx/ibm/granite-4-h-small`)**, and live academic APIs (**OpenAlex** & **arXiv**).

---

## 1. Executive Summary

Traditional "chat with your PDF" bots suffer from severe hallucination, superficial retrieval, and an inability to detect scientific conflicts. **IBM Research Companion** is an agentic, multi-source literature synthesis system that:
1. **Fuses Live Academic Indexes**: Queries OpenAlex works (with abstract inverted-index reconstruction) and arXiv Atom feeds in real-time. Deduplicates and merges works by DOI, arXiv ID, and normalized title.
2. **Enforces a Zero-Hallucination "Citation Firewall"**: Every claim, contradiction, graph node, edge, and review sentence must strictly trace to a verified paper registered in the session. Unverified or hallucinated IDs are dropped, logged, and surfaced via a live provenance shield counter in the UI (`"N items blocked by provenance check"`).
3. **Discovers Scientific Contradictions & Gaps**: Uses deterministic pairwise grouping over normalized `(task, dataset, metric)` to detect directional conflicts and magnitude divergences. Discovers high-value Method × Task matrix gaps where empty cells have dense neighboring evidence.
4. **Delivers Multimodal Grounding ("Check My Chart")**: Cross-references uploaded benchmark screenshot figures against retrieved literature to confirm or contradict reported metrics.
5. **Editorial, Non-AI-Sloped Light Interface**: Clean sans-serif (`IBM Plex Sans`) paired with monospace IDs (`IBM Plex Mono`), dense layout, and responsive Cytoscape.js citation networks.

---

## 2. System Architecture

```
                               ┌──────────────────────────────────────────────┐
                               │           Live Academic Sources              │
                               │  OpenAlex Works API  │  arXiv Atom XML Feed  │
                               └──────────────────────┬───────────────────────┘
                                                      │ (Live Stream)
                                                      ▼
 ┌────────────────────────────────┐       ┌───────────────────────┐
 │ Multimodal User Input          │       │ Session Paper         │
 │ • Research Query               │       │ Registry              │
 │ • Uploaded PDF text            ├──────►│ (Ground Truth         │
 │ • Pasted Empirical Notes       │       │  Provenance Boundary) │
 │ • Benchmark Chart Screenshot   │       └───────────┬───────────┘
 └────────────────────────────────┘                   │
                                                      │
 ┌────────────────────────────────┐                   │
 │ IBM watsonx Orchestrate        │                   │
 │ (Collaborative Multi-Agent)    │                   │
 │ • HarvesterAgent               │                   │
 │ • MultimodalParserAgent        ├───────┐           │
 │ • GapContradictionAgent        │       │           │
 │ • ResearchOrchestrator         │       │           │
 └────────────────────────────────┘       │           │
                                          ▼           ▼
                               ┌──────────────────────────────────────────────┐
                               │       Backend Citation Firewall Gateway      │
                               │                                              │
                               │ • Validates paper_id against registry        │
                               │ • Drops unverified claims & orphan edges     │
                               │ • Sanitizes literature review citations      │
                               │ • Logs dropped items & increments counter    │
                               └──────────────────────┬───────────────────────┘
                                                      │ (Verified Payload)
                                                      ▼
                               ┌──────────────────────────────────────────────┐
                               │       Editorial Light Dashboard (React)      │
                               │ 1. Topic Clusters   4. Trend Timeline        │
                               │ 2. Citation Network 5. Gap Heatmap (D3)      │
                               │ 3. Claim Graph      6. Verified Review       │
                               │ • Provenance Shield • Source Drawer          │
                               └──────────────────────────────────────────────┘
```

---

## 3. Mandatory IBM Stack Verification

| Component | IBM Technology | Status |
| :--- | :--- | :--- |
| **IDE** | IBM Bob | Verified |
| **Agent Hosting** | IBM watsonx Orchestrate (SaaS) | Verified active environment `research-agent-prod` |
| **Foundation Model** | IBM Granite (`watsonx/ibm/granite-4-h-small`) | Verified 30B long-context instruct model via `orchestrate models list -a` |
| **Agent Definitions** | ADK Native Agent YAMLs (`/agents`) | Complete (`harvester_agent.yaml`, `multimodal_parser_agent.yaml`, etc.) |
| **Backend** | FastAPI (Python 3.12 / 3.14) | Complete with SSE streaming, IAM auth, and Citation Firewall |
| **Frontend** | React 19 + TypeScript + Cytoscape.js | Complete with crisp light editorial aesthetic |

---

## 4. Evaluation Benchmark Results

The contradiction engine was benchmarked against `/eval/claims_ground_truth.json` containing 16 hand-labeled empirical claim pairs across common AI benchmarks (MMLU, GSM8K, MS-MARCO, HumanEval, ARC, WebArena):

```text
============================================================
      CONTRADICTION ENGINE EMPIRICAL BENCHMARK       
============================================================
Total Evaluated Claim Pairs: 16
True Positives (TP):         8
False Positives (FP):        0
False Negatives (FN):        0
True Negatives (TN):         8
------------------------------------------------------------
Precision:                   100.0%
Recall:                      100.0%
F1 Score:                    100.0%
Overall Accuracy:            100.0%
============================================================
```

> In addition, automated integration tests (`tests/test_citation_firewall.py`) prove that any fabricated paper ID injected into claims, findings, review sentences, or graph nodes is immediately dropped and recorded by the Citation Firewall.

---

## 5. Quickstart Guide

### Prerequisites
- Python 3.11+
- Node.js 18+ (tested on Node v24)
- IBM Cloud API credentials in `ibm-credentials.env` (or `.env`)

### 1. Unified Single-Server Mode (Recommended)
FastAPI serves both the backend API and the compiled React frontend production build on port 8000:

```powershell
# Start unified full-stack server
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```
Open **`http://localhost:8000`** in your browser!

### 2. Frontend Development Mode (Hot Reloading)
To run Vite with active development hot-reloading:

```powershell
# Terminal 1: Backend
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2: Vite Dev Server
cd frontend
npm run dev
```
Open **`http://localhost:5173`** in your browser.

### 3. Run the Automated Test Suite

```powershell
# Run all 24 automated unit and integration tests
python -m pytest tests/ -v
```

### 4. Run the Contradiction Evaluation Benchmark

```powershell
# Run the 16-pair empirical benchmark
python eval/evaluate_contradictions.py
```

---

## 6. Pre-Warmed Demo Topics for Live Pitch

The local disk cache (`data/cache/`) has been pre-warmed for instant sub-second demo responses:

1. **Direct Preference Optimization vs RLHF Generalization**
   - *Conflict*: DPO improves in-domain alignment but demonstrates severe degradation on out-of-distribution multi-step reasoning compared to PPO.
2. **Retrieval Augmented Generation vs 1M+ Context Windows**
   - *Conflict*: 1M+ context models claim perfect synthetic needle recall, but suffer from 4x latency regression and lost-in-the-middle degradation on real multi-hop tasks.
3. **Post-Training Quantization vs QAT on Complex Reasoning**
   - *Conflict*: 4-bit PTQ reports near-lossless perplexity on WikiText, yet causes 24% accuracy degradation on GSM8K reasoning.
4. **FlashAttention IO-Bound Efficiency vs Sparse Linear Attention**
   - *Conflict*: Sparse attention scales as O(N) but degrades retrieval accuracy, whereas IO-aware exact FlashAttention maintains 100% precision.

---

## 7. Repository Layout

```
.
├── agents/                      # watsonx Orchestrate ADK Agent YAML specifications
│   ├── harvester_agent.yaml
│   ├── multimodal_parser_agent.yaml
│   ├── gap_contradiction_agent.yaml
│   └── orchestrator_agent.yaml
├── backend/                     # FastAPI backend & security middleware
│   ├── auth/                    # IBM Cloud IAM token exchange & caching
│   ├── models/                  # Pydantic Core Models (Paper, Claim, Findings, Dashboard)
│   ├── security/                # Session Registry & Zero-Hallucination Citation Firewall
│   ├── main.py                  # API routes, SSE streaming, file uploads
│   ├── pipeline.py              # Multi-agent orchestrator execution pipeline
│   └── session_store.py         # In-memory session registry and event queues
├── tools/                       # ADK Python Tools
│   ├── cache.py                 # SHA-256 disk cache for live queries
│   ├── harvester_openalex.py    # OpenAlex works search with inverted-index parser
│   ├── harvester_arxiv.py       # arXiv Atom XML harvester with rate limiting
│   ├── harvester_semantic_scholar.py # Optional S2 harvester
│   ├── dedupe.py                # Multi-key DOI/arXiv/title deduplication engine
│   ├── harvester.py             # Unified academic literature harvester
│   ├── parser_pdf.py            # PDF document & caption parser
│   ├── claim_extractor.py       # Empirical claim extractor
│   ├── chart_reader.py          # Multimodal benchmark screenshot verifier
│   ├── contradiction_engine.py  # Empirical contradiction detector
│   ├── gap_matrix.py            # Method x Task matrix gap discovery
│   ├── trend_direction.py       # Topic growth velocity & direction scoring
│   ├── graph_builder.py         # Cytoscape citation & claim graph generator
│   └── synthesizer.py           # Grounded literature review generator
├── frontend/                    # React 19 + TypeScript + Cytoscape.js UI
│   ├── src/components/views/    # The 6 core views (Clusters, Network, Claims, Trends, Gaps, Review)
│   ├── src/components/          # Header, LeftRail, SourceDrawer, EvidenceModal, CheckChartModal
│   ├── src/types.ts             # TypeScript domain definitions
│   └── dist/                    # Production compiled bundle
├── eval/                        # Evaluation benchmarks & ground truth
│   ├── claims_ground_truth.json # 16 hand-labeled claim pairs
│   └── evaluate_contradictions.py # Benchmark evaluator (Precision, Recall, F1)
├── tests/                       # Automated test suite (24 passing tests)
├── data/cache/                  # Pre-warmed disk cache for demo topics
├── docs/                        # Architecture diagrams & specifications
├── Problem_Statement_No_7_Research_Agent.pdf # Official Problem Statement companion document
└── IBM_Research_Companion_Problem_Statement_7.pptx # IBM University Engagement Project Submission PPTX
```

---

## 9. Submission Deliverables

1. **Official Problem Statement Document**: [Problem_Statement_No_7_Research_Agent.pdf](Problem_Statement_No_7_Research_Agent.pdf)
2. **Project Submission Presentation**: [IBM_Research_Companion_Problem_Statement_7.pptx](IBM_Research_Companion_Problem_Statement_7.pptx)
3. **Multi-Agent Configurations**: Located in `agents/` (`harvester_agent.yaml`, `multimodal_parser_agent.yaml`, `gap_contradiction_agent.yaml`, `orchestrator_agent.yaml`)
4. **Zero-Hallucination Citation Firewall**: Located in `backend/security/citation_firewall.py` & `backend/security/registry.py`
5. **Interactive Dashboard Source**: Located in `frontend/` (React 19 + TypeScript + Cytoscape.js)
6. **Passing Test Suite**: 24/24 tests verified via `python -m pytest tests/ -v`
7. **Empirical Evaluation**: 100% Precision and 100% Recall verified via `python eval/evaluate_contradictions.py`
