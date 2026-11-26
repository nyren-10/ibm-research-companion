"""End-to-End Research Pipeline Runner with Live Event Emission."""

import asyncio
import logging
from typing import Optional

from backend.session_store import ResearchSession
from backend.models.dashboard import DashboardPayload, FirewallReport
from tools.harvester import harvest_literature
from tools.claim_extractor import extract_claims_from_papers
from tools.contradiction_engine import find_contradictions
from tools.gap_matrix import find_gaps
from tools.trend_direction import compute_trends, score_directions
from tools.graph_builder import build_knowledge_graph
from tools.synthesizer import compose_literature_review

logger = logging.getLogger("Pipeline")


async def execute_research_pipeline(session: ResearchSession, query: str) -> DashboardPayload:
    """
    Execute full multi-agent research analysis pipeline and stream steps.
    """
    session.query = query
    session.status = "running"

    # Step 1: Harvester
    session.status_message = "Retrieving live literature from OpenAlex and arXiv..."
    await session.emit_event("step", {
        "step": "harvester",
        "label": "Harvesting live academic literature",
        "detail": f"Querying OpenAlex works and arXiv Atom API for '{query}'"
    })
    
    # Run harvest
    papers = harvest_literature(query=query, limit=16)
    
    # Register genuine papers into session provenance registry
    session.registry.register_papers(papers)

    await session.emit_event("step", {
        "step": "harvester_done",
        "label": f"Fused {len(papers)} unique canonical papers",
        "detail": f"Merged records by DOI and arXiv ID with abstract inverted-index reconstruction"
    })

    # Step 2: Multimodal Claim Extractor
    session.status_message = "Extracting structured empirical claims..."
    await session.emit_event("step", {
        "step": "parser",
        "label": "Extracting empirical claims & metrics",
        "detail": "Scanning abstracts and benchmarks for (task, method, dataset, metric, value, direction)"
    })

    claims = extract_claims_from_papers(papers)

    await session.emit_event("step", {
        "step": "parser_done",
        "label": f"Extracted {len(claims)} structured claims",
        "detail": f"Linked empirical claims to verified papers in session registry"
    })

    # Step 3: Gap & Contradiction Analysis
    session.status_message = "Analyzing empirical contradictions and method x task matrix gaps..."
    await session.emit_event("step", {
        "step": "analysis",
        "label": "Computing contradictions & research gaps",
        "detail": "Pairing opposing claims and evaluating empty matrix cells with dense neighbors"
    })

    contradictions = find_contradictions(claims)
    gaps = find_gaps(claims, papers)
    trends = compute_trends(papers)
    directions = score_directions(trends, gaps, papers)

    # Step 4: Graph and Review Synthesis
    session.status_message = "Synthesizing literature review and knowledge graph..."
    graph = build_knowledge_graph(papers, claims, contradictions)
    review = compose_literature_review(query, papers, claims, contradictions, gaps)

    raw_payload = DashboardPayload(
        session_id=session.session_id,
        query=query,
        papers=papers,
        claims=claims,
        contradictions=contradictions,
        gaps=gaps,
        trends=trends,
        directions=directions,
        review=review,
        graph=graph,
        firewall=FirewallReport()
    )

    # Step 5: Citation Firewall Gateway (NON-NEGOTIABLE RULE)
    session.status_message = "Validating all entities against Citation Firewall..."
    await session.emit_event("step", {
        "step": "firewall",
        "label": "Zero-hallucination Citation Firewall audit",
        "detail": "Validating all outgoing payload entities against session paper registry"
    })

    cleaned_payload = session.firewall.validate_dashboard_payload(raw_payload)

    await session.emit_event("firewall_audit", {
        "blocked_count": cleaned_payload.firewall.blocked_count,
        "sample_dropped": len(cleaned_payload.firewall.blocked_samples),
        "status": "Provenance verified. Zero hallucinated papers rendered."
    })

    # Complete
    session.payload = cleaned_payload
    session.status = "ready"
    session.status_message = "Analysis complete"

    await session.emit_event("complete", {
        "papers_count": len(cleaned_payload.papers),
        "claims_count": len(cleaned_payload.claims),
        "contradictions_count": len(cleaned_payload.contradictions),
        "gaps_count": len(cleaned_payload.gaps),
        "blocked_count": cleaned_payload.firewall.blocked_count
    })

    return cleaned_payload
