# System Architecture & Provenance Verification

## 1. Zero-Hallucination Citation Firewall Architecture

```
                  ┌──────────────────────────────────────────────┐
                  │          Live Academic Sources               │
                  │   OpenAlex API  │  arXiv API  │  S2 (opt)    │
                  └──────────────────────┬───────────────────────┘
                                         │  (retrieved papers)
                                         ▼
                               ┌───────────────────┐
                               │ Session Paper     │
                               │ Registry          │
                               │ (Ground Truth)    │
                               └─────────┬─────────┘
                                         │
 ┌─────────────────────────┐             │
 │ LLM & Agent Outputs     │             │
 │ (Claims, Findings,      │             │
 │  Reviews, Graphs)       │             │
 └───────────┬─────────────┘             │
             │                           │
             ▼                           ▼
      ┌───────────────────────────────────────────┐
      │          Backend Citation Firewall        │
      │                                           │
      │  - Validates paper_id against registry    │
      │  - Drops ungrounded claims                │
      │  - Purges fabricated finding connections  │
      │  - Sanitizes literature review citations  │
      │  - Prunes invalid graph nodes & edges     │
      │  - Populates UI blocked_count counter     │
      └─────────────────────┬─────────────────────┘
                            │
                            ▼
              ┌───────────────────────────┐
              │ Cleaned Dashboard Payload │
              │ (Zero Hallucinated Papers)│
              └───────────────────────────┘
```

## 2. Core Data Models

1. **`Paper`**: Single source of truth instantiated only from genuine live academic API responses.
2. **`Claim`**: Atomic empirical claim parsed from literature or multimodal input. Guaranteed to trace back to a registered `paper_id`.
3. **Findings**:
   - `Contradiction`: Conflicting empirical directions or magnitude discrepancies.
   - `Gap`: Method x Task matrix gaps supported by neighbor papers.
   - `Direction`: High-value research trajectories with transparent velocity and gap scoring.
   - `Trend`: Topic trajectory computed over publication velocity.
4. **`LiteratureReview`**: Sentence-level claims and paper ID citations.
5. **`GraphData`**: Cytoscape-ready node/edge payload with strictly validated nodes and non-dangling edges.
6. **`DashboardPayload`**: Canonical end-to-end response payload containing papers, claims, findings, review, graph, and firewall audit report.

## 3. Provenance Verification Guarantees

- **No hallucinated papers**: An LLM cannot inject an arbitrary paper ID.
- **Fail-safe dropping**: Fabricated or corrupted paper references are logged and omitted rather than propagated to the UI.
- **Auditable blocked count**: `FirewallReport.blocked_count` and `FirewallReport.blocked_samples` empower a real-time provenance shield indicator in the UI.
