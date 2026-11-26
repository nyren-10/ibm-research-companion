"""Tests for Harvester and Deduplication tools."""

import pytest
from backend.models.paper import Paper
from tools.dedupe import merge_and_dedupe, normalize_title, normalize_doi, normalize_arxiv


def test_normalization_helpers():
    """Verify title, DOI, and arXiv normalization."""
    assert normalize_title("LoRA: Low-Rank Adaptation of Large Language Models!") == "lora lowrank adaptation of large language models"
    assert normalize_doi("https://doi.org/10.1145/12345.6789") == "10.1145/12345.6789"
    assert normalize_doi("doi:10.1145/12345.6789") == "10.1145/12345.6789"
    assert normalize_arxiv("2106.09685v2") == "2106.09685"
    assert normalize_arxiv("2106.09685") == "2106.09685"


def test_merge_and_dedupe_by_doi():
    """Verify papers sharing a DOI merge into a single canonical record."""
    p1 = Paper(
        id="openalex:W1",
        doi="10.1145/9999.0001",
        arxiv_id=None,
        title="Attention is All You Need",
        authors=["Vaswani et al."],
        year=2017,
        abstract="The dominant sequence transduction models...",
        cited_by_count=50000,
        source_apis=["openalex"]
    )
    p2 = Paper(
        id="arxiv:1706.03762",
        doi="10.1145/9999.0001",
        arxiv_id="1706.03762",
        title="Attention is All You Need",
        authors=["Ashish Vaswani", "Noam Shazeer"],
        year=2017,
        abstract="The dominant sequence transduction models are based on complex recurrent or convolutional neural networks...",
        cited_by_count=48000,
        source_apis=["arxiv"]
    )

    deduped = merge_and_dedupe([p1, p2])
    assert len(deduped) == 1
    canonical = deduped[0]
    assert canonical.doi == "10.1145/9999.0001"
    assert canonical.arxiv_id == "1706.03762"
    assert "openalex" in canonical.source_apis
    assert "arxiv" in canonical.source_apis
    assert canonical.cited_by_count == 50000
    assert len(canonical.authors) == 3


def test_merge_and_dedupe_by_arxiv():
    """Verify papers with matching arXiv ID merge."""
    p1 = Paper(
        id="arxiv:2301.00001",
        arxiv_id="2301.00001",
        title="Empirical Paper A",
        source_apis=["arxiv"]
    )
    p2 = Paper(
        id="openalex:W2",
        arxiv_id="2301.00001v3",
        title="Empirical Paper A",
        source_apis=["openalex"]
    )

    deduped = merge_and_dedupe([p1, p2])
    assert len(deduped) == 1
    assert set(deduped[0].source_apis) == {"arxiv", "openalex"}
