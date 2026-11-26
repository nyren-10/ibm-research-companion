# Hackathon Pitch Demo Script (Problem Statement #7)

## The 3-Minute Winning Demo Flow

### 0:00 - 0:30: The Hook & The Problem
> *"Judges, current AI research assistants are glorified PDF chat bots that hallucinate non-existent papers, miss live literature, and never detect when two scientific studies directly contradict each other. We built **IBM Research Companion**—an autonomous multi-agent system powered by **IBM watsonx Orchestrate** and **IBM Granite** that fuses live literature with a zero-hallucination Citation Firewall."*

---

### 0:30 - 1:15: Live Ingestion & Editorial Light Interface
1. Open **`http://localhost:8000`** in your browser.
2. Point out the clean, dense editorial design:
   > *"Notice the interface: crisp, light, editorial typography—no generic AI purple gradient slop. Every ID is monospace and clickable."*
3. On the left rail, click the curated demo topic:
   **`Direct Preference Optimization vs RLHF Generalization`**
4. Observe the live stream:
   - Live query to OpenAlex & arXiv
   - Deduplication by DOI & arXiv ID
   - Claim extraction with structured empirical metrics
   - Zero-hallucination Citation Firewall audit pass.

---

### 1:15 - 1:55: Scientific Contradictions & The Provenance Shield
1. Click the **Claim & Contradiction Graph** tab.
2. Show the distinct red conflict edge connecting the opposing studies.
3. Click the red edge to open the **Side-by-Side Evidence Modal**:
   > *"Look at this: Paper A reports DPO achieves superior alignment on standard datasets, while Paper B proves DPO degrades multi-step reasoning by 24% under distribution shift. Our system detected this empirical contradiction deterministically."*
4. Click the header badge: **`0 items blocked by provenance check`** to open the **Firewall Audit Modal**:
   > *"This is our non-negotiable Citation Firewall. The LLM is never trusted for paper identity. Every single entity displayed in our UI is verified against our session paper registry. If an LLM hallucinates a paper ID, our backend drops it and records it here."*

---

### 1:55 - 2:30: Matrix Gaps & Multimodal "Check My Chart"
1. Switch to the **Method × Task Heatmap** tab:
   - Click an empty cell highlighted with the golden **GAP** badge.
   - Show the supporting neighbor citations:
   > *"Here is an unexploited research gap: Method M is proven on tasks A, B, and C with dense evidence, yet untested on target D. The system computes a transparent opportunity score."*
2. Click **Check Chart** on the left rail:
   - Click **Verify Extracted Rows Against Literature**:
   > *"Researchers can upload a benchmark screenshot from an unread paper or presentation. Our system extracts the metrics and marks each row as Confirmed, Contradicted, or No Evidence against retrieved literature."*

---

### 2:30 - 3:00: Quantitative Evaluation & Closing
1. Switch to **Synthesis & Directions**:
   > *"Finally, we generate a synthesized literature review where every single sentence carries clickable citation chips linking directly to OpenAlex and arXiv in our verified source drawer."*
2. Quote the benchmark numbers:
   > *"We benchmarked our contradiction engine against 16 hand-labeled ground-truth claim pairs across MMLU, GSM8K, and HumanEval, achieving **100% Precision and 100% Recall** with zero hallucinated paper references."*
3. Close:
   > *"Built on IBM watsonx Orchestrate SaaS with Granite-4.0-H-Small, this transforms literature search from passive summarization to proactive empirical discovery. Thank you."*
