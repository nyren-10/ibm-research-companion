"""Unit tests for Claim Extractor, Contradiction Engine, Gap Matrix, and Chart Reader."""

import pytest
from backend.models.paper import Paper
from backend.models.claim import Claim
from tools.claim_extractor import extract_claims_heuristic
from tools.contradiction_engine import find_contradictions
from tools.gap_matrix import find_gaps, build_method_task_matrix
from tools.trend_direction import compute_trends, score_directions
from tools.chart_reader import verify_chart_against_literature


def test_heuristic_claim_extraction():
    """Verify heuristic claim extractor parses direction, dataset, and metric."""
    sample_text = (
        "On MMLU, Granite-3.1-8B achieves 68.4% Accuracy and outperforms Llama-3.1-8B. "
        "However, on GSM8K, the baseline method degrades accuracy to 42.1% under zero-shot conditions."
    )
    claims = extract_claims_heuristic(sample_text, paper_id="openalex:W100")
    assert len(claims) >= 2
    c1 = claims[0]
    assert c1.dataset == "MMLU"
    assert c1.direction == "improves"
    assert c1.value == 68.4
    
    c2 = claims[1]
    assert c2.dataset == "GSM8K"
    assert c2.direction == "degrades"


def test_contradiction_detection():
    """Verify detection of directional and magnitude contradictions across papers."""
    c1 = Claim(
        id="c1",
        text="Method improves accuracy on GSM8K to 85.0%",
        paper_id="paper_1",
        task="Mathematical Reasoning",
        dataset="GSM8K",
        metric="Accuracy",
        value=85.0,
        direction="improves"
    )
    c2 = Claim(
        id="c2",
        text="Method degrades accuracy on GSM8K under distribution shift",
        paper_id="paper_2",
        task="Mathematical Reasoning",
        dataset="GSM8K",
        metric="Accuracy",
        value=52.0,
        direction="degrades"
    )

    contradictions = find_contradictions([c1, c2])
    assert len(contradictions) == 1
    assert contradictions[0].conflict_type == "direction"
    assert contradictions[0].shared_dataset == "GSM8K"
    assert "paper_1" in contradictions[0].supporting_paper_ids
    assert "paper_2" in contradictions[0].supporting_paper_ids


def test_gap_discovery():
    """Verify empty matrix cell with dense neighbors is flagged as high-value gap."""
    papers = [
        Paper(id="p1", title="LoRA for NLP", topics=["NLP", "Code"], source_apis=["arxiv"]),
        Paper(id="p2", title="LoRA for Vision", topics=["Vision"], source_apis=["arxiv"]),
        Paper(id="p3", title="Prefix Tuning for Vision", topics=["Vision", "Robotics"], source_apis=["arxiv"])
    ]
    claims = [
        Claim(id="c1", text="LoRA on NLP", paper_id="p1", method="LoRA", task="NLP", direction="improves"),
        Claim(id="c2", text="LoRA on Vision", paper_id="p2", method="LoRA", task="Vision", direction="improves"),
        Claim(id="c3", text="Prefix on Vision", paper_id="p3", method="Prefix Tuning", task="Vision", direction="improves"),
        Claim(id="c4", text="Prefix on Robotics", paper_id="p3", method="Prefix Tuning", task="Robotics", direction="improves")
    ]

    gaps = find_gaps(claims, papers, min_neighbor_density=2)
    # LoRA on Robotics should be flagged as an empty cell gap with dense neighbors
    assert len(gaps) > 0
    top_gap = gaps[0]
    assert top_gap.gap_score > 0.0
    assert len(top_gap.supporting_paper_ids) > 0


def test_chart_verification_flow():
    """Verify 'check my chart' logic compares rows against retrieved literature."""
    papers = [Paper(id="p1", title="Granite Benchmarks", source_apis=["arxiv"])]
    claims = [
        Claim(
            id="c1",
            text="Granite achieves 68.4% on MMLU",
            paper_id="p1",
            method="Granite-3.1-8B",
            dataset="MMLU",
            metric="Accuracy",
            value=68.4,
            direction="improves"
        )
    ]
    chart_rows = [
        {"method": "Granite-3.1-8B", "dataset": "MMLU", "metric": "Accuracy", "value": 68.4},
        {"method": "Unknown-Model", "dataset": "Unseen-Task", "metric": "F1", "value": 99.0}
    ]

    results = verify_chart_against_literature(chart_rows, claims, papers)
    assert len(results) == 2
    assert results[0]["status"] == "confirmed"
    assert results[1]["status"] == "no_evidence"
