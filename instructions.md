You are my senior full-stack and AI systems engineering partner. We are building a hackathon submission for an IBM hackathon, Problem Statement #7: Research Agent. Work in phases, stop at the end of each phase, show me what you did and how to verify it, and wait for my confirmation before continuing. Do not dump the whole codebase at once.

## 0. WORKING RULES
- Before using any `orchestrate` CLI command, ADK YAML field, or Orchestrate API, check the watsonx-orchestrate-adk-docs MCP server and `orchestrate <cmd> --help`. Never guess flags or schemas.
- Secrets (IBM Cloud API key, service instance URL, Semantic Scholar key) live only in `.env` files that are gitignored. Never print or commit them. Provide `.env.example`.
- Small, testable steps. Every tool gets a runnable test. Prefer simple, readable code.
- If something is unavailable (a model ID, an endpoint), say so and propose a fallback instead of inventing it.

## 1. PRODUCT
Build an agentic AI research companion, not a "chat with your PDF" bot. It must:
1. Fuse live academic sources: OpenAlex, arXiv, Semantic Scholar (optional). Dedupe and merge records by DOI, then arXiv ID, then normalized title.
2. Accept multimodal input: a research query, uploaded PDFs, pasted notes, and screenshots of benchmark charts or figures. Extract structured claims and cross-check them against the live literature.
3. Provide a predictive and agentic layer: emerging trends, contradictions across studies, concrete citation gaps (for example "method M is applied to tasks A, B, C but untested on D"), and ranked high-value research directions.
4. Deliver an interactive dashboard: clickable topic clusters, citation network, claim/knowledge graph, trend timeline, gap heatmap, and a verified-source drawer.

## 2. NON-NEGOTIABLE RULES
- Zero hallucinated papers. Every claim, node, edge, citation and sentence shown in the UI must trace to a paper ID (OpenAlex ID, DOI, or arXiv ID) that was actually retrieved in the current session.
- Implement a backend "citation firewall": validate every outgoing payload against the session's retrieved-paper registry. Anything that fails validation is dropped and logged, never rendered. Expose a counter in the UI ("N items blocked by provenance check") so we can demo it.
- LLM output is never trusted as a source of paper identity. Papers come only from API responses. The LLM may reference papers only by IDs we give it, and the firewall checks that.
- Contradictions, gaps and trend scores are computed by deterministic code over structured data. Granite is used only where language understanding is needed: claim extraction, pairwise NLI judgment on pre-matched pairs, reading chart images, and writing short rationales.
- UI design: crisp, dense, editorial, interactive. A neutral light or dark base with ONE accent color, a clean sans-serif plus monospace for IDs. NO purple/blue AI gradients, NO glassmorphism, NO generic dashboard-template look.

## 3. MANDATORY STACK
- IBM Bob (this IDE)
- IBM watsonx Orchestrate (SaaS) hosting the multi-agent system and tools, built with the ADK (Python tools + agent YAML)
- IBM Granite as the model family for all agents. Use `orchestrate models list` to find the available Granite IDs and prefer ones marked as preferred. For chart/image reading use a Granite Vision model; if Orchestrate does not expose it as an agent model, call it from the backend via watsonx.ai and feed the extracted rows to the agents as text.
- Backend: Python 3.12, FastAPI. Frontend: React + Vite + TypeScript, Cytoscape.js for graphs, D3 for timelines and heatmap.

## 4. CORE DATA MODEL (single source of truth)
Paper: id, doi, arxiv_id, openalex_id, title, authors, year, venue, abstract, cited_by_count, referenced_works, concepts/topics, counts_by_year, url, source_apis[]

Claim: id, text, paper_id, evidence_snippet, task, method, dataset, metric, value, direction (improves | degrades | no_effect), conditions, origin (literature | user_pdf | user_note | user_chart), confidence

Finding types, each carrying a list of supporting claim IDs and paper IDs:
- Contradiction: claim_a, claim_b, shared (task, dataset, metric), conflict_type (direction | magnitude), nli_label, rationale
- Gap: method, untested_target, neighbor_evidence_count, supporting_paper_ids, gap_score
- Direction: title, score_breakdown, rationale, supporting_ids
- Trend: topic, yearly_counts, velocity

## 5. AGENTS AND TOOLS (watsonx Orchestrate)
- Harvester Agent. Tools: openalex_search, arxiv_search, semantic_scholar_search (optional, skip gracefully with no key), merge_and_dedupe. Returns real papers with abstracts, years, DOIs, and citation links.
  - OpenAlex: send a `mailto` param; use abstract_inverted_index reconstruction, referenced_works, counts_by_year, topics.
  - arXiv: Atom API, respect roughly 1 request per 3 seconds, parse with feedparser or ElementTree.
  - Cache every API response on disk (keyed by query) and handle 429/timeouts with backoff.
- Multimodal Parser Agent. Tools: parse_pdf (text + tables + figure captions), extract_claims (Granite, structured JSON output validated with Pydantic, retry on invalid JSON), read_chart (image to rows of method/dataset/metric/value).
- Gap & Contradiction Agent. Tools: find_contradictions (group claims by normalized task+dataset+metric; flag direction conflicts or value gaps beyond tolerance; run Granite NLI only on matched pairs), build_method_task_matrix and find_gaps (method x task matrix from topics and extracted claims; a gap is an empty cell whose row and column neighbors are dense), trend_series (from counts_by_year and arXiv recency), score_directions (transparent weighted score of growth velocity, gap score, recency; Granite writes only the rationale).
- Orchestrator / Synthesis Agent. Coordinates the three collaborators, then composes a structured literature review where every sentence is tagged with claim IDs and paper IDs, plus a forecast of emerging directions. Final output must be a single JSON payload matching the dashboard contract in section 6, never free text alone.
- Use agent YAML with clear instructions, collaborator relationships, and Granite models. Tools return JSON only.

## 6. BACKEND
- IAM token exchange: POST https://iam.cloud.ibm.com/identity/token with the API key (grant_type urn:ibm:params:oauth:grant-type:apikey), cache the bearer token and refresh before expiry.
- Call the Orchestrate runs endpoint on my service instance URL (verify the exact path and streaming format in the docs; I believe it is POST .../v1/orchestrate/runs?stream=true) and stream events to the frontend over SSE.
- Session store: retrieved-paper registry, claims, findings. All responses pass through the citation firewall.
- Endpoints: POST /api/research (query), POST /api/upload (PDF, note, image), GET /api/stream/{session_id}, GET /api/paper/{id}, GET /api/session/{id}/graph.
- Dashboard payload: { papers[], claims[], contradictions[], gaps[], trends[], directions[], review{sections[{text, claim_ids, paper_ids}]}, graph{nodes[], edges[]}, firewall{blocked_count, blocked_samples} }
- Fallback: if Orchestrate is unreachable, a clearly flagged mode that runs the same Python tools directly and calls Granite through watsonx.ai, so the demo never dies. Label it in the UI.
- Pre-warm cache for 3 to 4 demo topics chosen because they have documented conflicting results.

## 7. FRONTEND
Layout: left rail for input (query box, drop zone for PDF/notes/chart image), main canvas with tabs, right-hand verified-source drawer.
Views:
1. Topic cluster map: clickable clusters; clicking filters every other view.
2. Citation network: nodes are papers, sized by citations, colored by year; click opens the source drawer.
3. Claim graph: papers and claims; contradictions drawn as red edges that open a side-by-side evidence panel (both papers, snippets, shared task/dataset/metric, NLI rationale).
4. Trend timeline: yearly publication counts per topic with arXiv recency.
5. Gap heatmap: method x task matrix; clicking an empty cell shows the supporting neighbor papers and the gap score breakdown.
6. Review and Directions: the literature review with sentence-level citation chips; ranked research directions with visible score breakdowns.
Source drawer: title, authors, year, DOI/arXiv/OpenAlex links, abstract, extracted claims, and which findings cite this paper. Every chip, node, and sentence is clickable back to it.
Multimodal "check my chart" flow: user uploads a benchmark screenshot; show extracted rows, then each row marked confirmed, contradicted, or no evidence against retrieved literature, with linked papers.
Streaming UX: show agent steps live (retrieving, extracting, verifying) with real counts, not fake spinners.

## 8. EVALUATION
Create /eval with 15 to 20 hand-labeled claim pairs (contradiction yes/no) and a script that reports precision and recall for find_contradictions. Also add tests proving the firewall drops a fabricated paper ID. I will quote these numbers in the pitch.

## 9. REPO LAYOUT
/tools (ADK Python tools), /agents (agent YAML), /backend (FastAPI), /frontend, /eval, /data/cache, /docs (architecture diagram, README with setup + demo script)

## 10. PHASES (stop after each and wait for my go-ahead)
Phase 1: Repo scaffold, .env.example, Pydantic models for Paper/Claim/findings, the citation firewall with tests.
Phase 2: Harvester tools (OpenAlex, arXiv, optional Semantic Scholar, merge/dedupe, caching) with tests, imported into Orchestrate and verified.
Phase 3: Parser tools (PDF, claim extraction, chart reading) and the Gap & Contradiction tools, with the eval set.
Phase 4: Agent YAMLs (collaborators + orchestrator), imported and tested in Orchestrate chat, producing the dashboard JSON.
Phase 5: FastAPI backend with IAM auth, runs streaming, firewall middleware, upload endpoints, fallback mode.
Phase 6: Frontend dashboard, all six views, source drawer, chart-check flow.
Phase 7: Polish: demo topics pre-warmed, error states, README, pitch demo script, screenshots.

Begin with Phase 1 only. First confirm you understand the plan in a few lines, list any assumptions or open questions, then start.