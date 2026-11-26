"""Graph construction tool for Cytoscape.js citation and claim knowledge networks."""

from typing import List, Set
from backend.models.paper import Paper
from backend.models.claim import Claim
from backend.models.findings import Contradiction
from backend.models.graph import GraphNode, GraphEdge, GraphData


def build_knowledge_graph(
    papers: List[Paper],
    claims: List[Claim],
    contradictions: List[Contradiction]
) -> GraphData:
    """
    Construct combined Citation Network and Claim Knowledge Graph.
    - Paper nodes: sized by citations, tagged with year and venue.
    - Claim nodes: linked to their source paper.
    - Contradiction edges: red highlighted links connecting conflicting claims.
    """
    nodes: List[GraphNode] = []
    edges: List[GraphEdge] = []
    paper_ids_set: Set[str] = {p.id for p in papers}

    # 1. Paper nodes
    for p in papers:
        nodes.append(
            GraphNode(
                id=p.id,
                label=p.title[:45] + ("..." if len(p.title) > 45 else ""),
                type="paper",
                year=p.year,
                citations=p.cited_by_count,
                paper_id=p.id,
                data={
                    "full_title": p.title,
                    "authors": p.authors,
                    "year": p.year,
                    "citations": p.cited_by_count,
                    "venue": p.venue or "Academic Venue",
                    "doi": p.doi,
                    "arxiv_id": p.arxiv_id,
                    "topics": p.topics
                }
            )
        )

    # 2. Citation edges between retrieved papers
    edge_counter = 0
    for p in papers:
        for ref in p.referenced_works:
            target_id = f"openalex:{ref}" if not ref.startswith("openalex:") else ref
            if target_id in paper_ids_set and target_id != p.id:
                edge_counter += 1
                edges.append(
                    GraphEdge(
                        id=f"edge_cite_{edge_counter}",
                        source=p.id,
                        target=target_id,
                        relation="cites",
                        weight=1.0,
                        data={"type": "citation"}
                    )
                )

    # 3. Claim nodes and source edges
    claim_id_set: Set[str] = set()
    for c in claims[:20]:  # Retain top 20 prominent claims for clean graph density
        claim_id_set.add(c.id)
        nodes.append(
            GraphNode(
                id=c.id,
                label=f"[{c.method}] {c.direction}: {c.dataset}",
                type="claim",
                paper_id=c.paper_id,
                data={
                    "text": c.text,
                    "task": c.task,
                    "method": c.method,
                    "dataset": c.dataset,
                    "metric": c.metric,
                    "value": c.value,
                    "direction": c.direction,
                    "confidence": c.confidence
                }
            )
        )
        edge_counter += 1
        edges.append(
            GraphEdge(
                id=f"edge_claim_{edge_counter}",
                source=c.paper_id,
                target=c.id,
                relation="claims",
                weight=1.2,
                data={"type": "claim_link"}
            )
        )

    # 4. Contradiction edges (highlighted in red)
    for idx, contra in enumerate(contradictions):
        if contra.claim_a_id in claim_id_set and contra.claim_b_id in claim_id_set:
            edge_counter += 1
            edges.append(
                GraphEdge(
                    id=f"edge_contra_{edge_counter}",
                    source=contra.claim_a_id,
                    target=contra.claim_b_id,
                    relation="contradicts",
                    weight=3.0,
                    data={
                        "type": "contradiction",
                        "color": "#e11d48",  # Rose/crimson
                        "conflict_type": contra.conflict_type,
                        "rationale": contra.rationale
                    }
                )
            )

    return GraphData(nodes=nodes, edges=edges)
