"""Unit tests for Pydantic core data models."""

import pytest
from pydantic import ValidationError

from backend.models import (
    Paper,
    YearCitationCount,
    Claim,
    Contradiction,
    Gap,
    Direction,
    Trend,
    GraphNode,
    GraphEdge,
    GraphData,
    ReviewSection,
    LiteratureReview,
    DashboardPayload,
    FirewallReport,
)


def test_paper_model_valid():
    """Verify Paper model instantiates correctly with full fields."""
    paper = Paper(
        id="openalex:W4285719001",
        doi="10.1145/3292500.3330964",
        arxiv_id="2005.11401",
        openalex_id="W4285719001",
        title="Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks",
        authors=["Patrick Lewis", "Ethan Perez"],
        year=2020,
        venue="NeurIPS",
        abstract="We explore retrieval-augmented generation models...",
        cited_by_count=4500,
        referenced_works=["openalex:W100", "openalex:W101"],
        concepts=["Computer science", "Natural language processing"],
        topics=["Language Models", "Information Retrieval"],
        counts_by_year=[YearCitationCount(year=2021, cited_by_count=800)],
        url="https://arxiv.org/abs/2005.11401",
        source_apis=["openalex", "arxiv"]
    )
    assert paper.id == "openalex:W4285719001"
    assert paper.year == 2020
    assert paper.cited_by_count == 4500
    assert len(paper.authors) == 2


def test_paper_model_validation_failure():
    """Verify Paper model rejects invalid fields like negative citation counts."""
    with pytest.raises(ValidationError):
        Paper(
            id="p1",
            title="Invalid Paper",
            cited_by_count=-5  # Negative citation count violates ge=0
        )


def test_claim_model_valid():
    """Verify Claim model instantiates with proper literals and constraints."""
    claim = Claim(
        id="claim_01",
        text="Dense retrieval improves Recall@20 by 14% over BM25 on MS-MARCO.",
        paper_id="openalex:W4285719001",
        evidence_snippet="On MS-MARCO, dense retrieval achieved 84% Recall@20 compared to 70% for BM25.",
        task="Passage Retrieval",
        method="DPR",
        dataset="MS-MARCO",
        metric="Recall@20",
        value=84.0,
        direction="improves",
        origin="literature",
        confidence=0.95
    )
    assert claim.id == "claim_01"
    assert claim.direction == "improves"
    assert claim.confidence == 0.95


def test_contradiction_model():
    """Verify Contradiction model captures conflicting claims and rationale."""
    contra = Contradiction(
        id="contra_01",
        claim_a_id="claim_01",
        claim_b_id="claim_02",
        shared_task="Passage Retrieval",
        shared_dataset="MS-MARCO",
        shared_metric="Recall@20",
        conflict_type="direction",
        nli_label="contradiction",
        rationale="Claim A reports dense retrieval improves over BM25, while Claim B observes degradation under out-of-domain shift.",
        supporting_paper_ids=["openalex:W4285719001", "openalex:W4285719002"],
        supporting_claim_ids=["claim_01", "claim_02"]
    )
    assert contra.conflict_type == "direction"
    assert len(contra.supporting_paper_ids) == 2


def test_gap_model():
    """Verify Gap model structure."""
    gap = Gap(
        id="gap_01",
        method="Direct Preference Optimization (DPO)",
        untested_target="Code Vulnerability Repair",
        neighbor_evidence_count=8,
        supporting_paper_ids=["paper_a", "paper_b"],
        supporting_claim_ids=["claim_a"],
        gap_score=0.87
    )
    assert gap.gap_score == 0.87
    assert gap.neighbor_evidence_count == 8


def test_direction_model():
    """Verify Direction model with transparent scoring."""
    direction = Direction(
        id="dir_01",
        title="Cross-lingual Preference Optimization for Low-resource Dialects",
        score_breakdown={"growth_velocity": 0.88, "gap_score": 0.92, "recency": 0.95, "composite": 0.91},
        rationale="Emerging velocity in multilingual LLMs combined with sparse evaluations in low-resource settings.",
        supporting_paper_ids=["paper_a", "paper_c"],
        supporting_claim_ids=["claim_1", "claim_3"]
    )
    assert direction.score_breakdown["composite"] == 0.91


def test_dashboard_payload_serialization():
    """Verify full dashboard payload serializes cleanly to dict and JSON."""
    payload = DashboardPayload(
        session_id="sess_123",
        query="retrieval augmented generation",
        papers=[
            Paper(id="p1", title="Paper 1", authors=["Alice"], year=2023)
        ],
        claims=[
            Claim(id="c1", text="Method improves accuracy", paper_id="p1", direction="improves")
        ],
        contradictions=[],
        gaps=[],
        trends=[
            Trend(id="t1", topic="RAG", yearly_counts={"2022": 50, "2023": 180}, velocity=2.6, supporting_paper_ids=["p1"])
        ],
        directions=[],
        review=LiteratureReview(
            title="Synthesis",
            sections=[
                ReviewSection(id="s1", text="RAG enhances generation accuracy.", claim_ids=["c1"], paper_ids=["p1"])
            ]
        ),
        graph=GraphData(
            nodes=[GraphNode(id="p1", label="Paper 1", type="paper", year=2023)],
            edges=[]
        ),
        firewall=FirewallReport(blocked_count=0)
    )

    data_dict = payload.model_dump()
    assert data_dict["session_id"] == "sess_123"
    assert len(data_dict["papers"]) == 1
    assert data_dict["review"]["sections"][0]["paper_ids"] == ["p1"]
