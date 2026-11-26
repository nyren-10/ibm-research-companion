"""Unit test asserting evaluation benchmark metrics."""

import pytest
from eval.evaluate_contradictions import run_contradiction_evaluation


def test_contradiction_benchmark_metrics():
    """Verify contradiction detection achieves >= 90% Precision and Recall."""
    metrics = run_contradiction_evaluation()
    assert metrics["precision"] >= 0.90
    assert metrics["recall"] >= 0.90
    assert metrics["f1_score"] >= 0.90
    assert metrics["accuracy"] >= 0.90
    assert metrics["total_pairs"] >= 15
