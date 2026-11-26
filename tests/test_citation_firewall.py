"""Unit tests for the Citation Firewall and Session Paper Registry.

Guarantees the zero-hallucination non-negotiable rule:
Any paper ID, claim, finding, review sentence, graph node, or edge not
present in the session paper registry is dropped and logged.
"""

import pytest
from backend.models import (
    Paper,
    Claim,
    Contradiction,
    Gap,
    Direction,
    Trend,
    ReviewSection,
    LiteratureReview,
    GraphNode,
    GraphEdge,
    GraphData,
    DashboardPayload,
    FirewallReport,
)
from backend.security import SessionPaperRegistry, CitationFirewall, normalize_id


@pytest.fixture
def session_registry():
    """Create a test paper registry with two genuine papers."""
    reg = SessionPaperRegistry(session_id="test_sess_01")
    paper1 = Paper(
        id="openalex:W100",
        doi="10.1016/j.artint.2023.103987",
        arxiv_id="2301.00001",
        openalex_id="W100",
        title="Scalable Multi-Agent Orchestration",
        authors=["John Doe", "Jane Smith"],
        year=2023,
        source_apis=["openalex", "arxiv"]
    )
    paper2 = Paper(
        id="arxiv:2302.99999",
        doi=None,
        arxiv_id="2302.99999",
        openalex_id=None,
        title="Empirical Benchmarks for Reasoning Agents",
        authors=["Alice Johnson"],
        year=2023,
        source_apis=["arxiv"]
    )
    reg.register_paper(paper1)
    reg.register_paper(paper2)
    return reg


def test_registry_lookup_and_normalization(session_registry):
    """Verify registry resolves direct IDs, normalized DOIs, and arXiv identifiers."""
    assert session_registry.is_registered("openalex:W100")
    assert session_registry.is_registered("arxiv:2302.99999")
    # Normalized DOI lookup
    assert session_registry.is_registered("10.1016/j.artint.2023.103987")
    assert session_registry.is_registered("https://doi.org/10.1016/j.artint.2023.103987")
    # Normalized arXiv lookup
    assert session_registry.is_registered("2301.00001")
    assert session_registry.is_registered("https://arxiv.org/abs/2301.00001")

    # Unregistered/hallucinated ID
    assert not session_registry.is_registered("openalex:W99999999")
    assert not session_registry.is_registered("arxiv:9999.99999")
    assert not session_registry.is_registered("fake_paper_id")


def test_firewall_blocks_fabricated_claim(session_registry):
    """Verify firewall admits verified claims and drops claims with fabricated papers."""
    firewall = CitationFirewall(session_registry)

    valid_claim = Claim(
        id="c1",
        text="Method achieves 92% accuracy on GSM8K.",
        paper_id="openalex:W100",
        direction="improves"
    )
    fake_claim = Claim(
        id="c_fake",
        text="Fabricated claim citing non-existent research.",
        paper_id="hallucinated_paper_xyz",
        direction="improves"
    )

    assert firewall.validate_claim(valid_claim) is not None
    assert firewall.validate_claim(fake_claim) is None
    assert firewall.blocked_count == 1
    assert firewall.blocked_samples[0]["entity_type"] == "claim"
    assert firewall.blocked_samples[0]["entity_id"] == "c_fake"


def test_firewall_blocks_fabricated_findings(session_registry):
    """Verify firewall drops contradictions, gaps, and directions citing unverified papers."""
    firewall = CitationFirewall(session_registry)

    # Valid contradiction citing genuine papers
    valid_contra = Contradiction(
        id="contra_valid",
        claim_a_id="c1",
        claim_b_id="c2",
        rationale="Conflict between paper 1 and paper 2",
        supporting_paper_ids=["openalex:W100", "arxiv:2302.99999"]
    )
    # Fabricated contradiction citing hallucinated paper
    fake_contra = Contradiction(
        id="contra_fake",
        claim_a_id="c1",
        claim_b_id="c3",
        rationale="Fake conflict",
        supporting_paper_ids=["openalex:W100", "fabricated_paper_99"]
    )

    assert firewall.validate_contradiction(valid_contra) is not None
    assert firewall.validate_contradiction(fake_contra) is None
    assert firewall.blocked_count == 1

    # Fabricated Gap
    fake_gap = Gap(
        id="gap_fake",
        method="DPO",
        untested_target="Robotics",
        supporting_paper_ids=["hallucinated_paper_123"],
        gap_score=0.9
    )
    assert firewall.validate_gap(fake_gap) is None
    assert firewall.blocked_count == 2

    # Fabricated Direction
    fake_direction = Direction(
        id="dir_fake",
        title="Spurious AI direction",
        score_breakdown={"score": 0.95},
        rationale="Imagined basis",
        supporting_paper_ids=["hallucinated_paper_456"]
    )
    assert firewall.validate_direction(fake_direction) is None
    assert firewall.blocked_count == 3


def test_firewall_review_section_sanitization(session_registry):
    """Verify literature review sections with fabricated citations are sanitized or dropped."""
    firewall = CitationFirewall(session_registry)

    # Section with mixed citations (one valid, one fake) -> sanitized to valid only
    mixed_section = ReviewSection(
        id="s_mixed",
        text="Prior work demonstrated scalable orchestration in multi-agent environments.",
        claim_ids=["c1"],
        paper_ids=["openalex:W100", "hallucinated_paper_777"]
    )
    sanitized = firewall.validate_review_section(mixed_section)
    assert sanitized is not None
    assert sanitized.paper_ids == ["openalex:W100"]
    assert firewall.blocked_count == 1

    # Section with ONLY fabricated citations -> dropped entirely
    pure_fake_section = ReviewSection(
        id="s_pure_fake",
        text="A non-existent theorem guarantees quadratic speedup.",
        claim_ids=["c_fake"],
        paper_ids=["hallucinated_paper_888"]
    )
    dropped = firewall.validate_review_section(pure_fake_section)
    assert dropped is None
    assert firewall.blocked_count == 2


def test_firewall_graph_pruning(session_registry):
    """Verify graph nodes for hallucinated papers and dangling edges are pruned."""
    firewall = CitationFirewall(session_registry)

    graph = GraphData(
        nodes=[
            GraphNode(id="openalex:W100", label="Real Paper 1", type="paper"),
            GraphNode(id="fake_paper_node", label="Hallucinated Paper", type="paper"),
            GraphNode(id="claim_01", label="Valid Claim", type="claim")
        ],
        edges=[
            GraphEdge(id="e1", source="openalex:W100", target="claim_01", relation="claims"),
            GraphEdge(id="e2", source="fake_paper_node", target="claim_01", relation="claims")
        ]
    )

    valid_claim_ids = {"claim_01"}
    cleaned_graph = firewall.validate_graph(graph, valid_claim_ids)

    # fake_paper_node must be dropped
    surviving_node_ids = {n.id for n in cleaned_graph.nodes}
    assert "openalex:W100" in surviving_node_ids
    assert "claim_01" in surviving_node_ids
    assert "fake_paper_node" not in surviving_node_ids

    # Edge e2 connected to fake_paper_node must be dropped
    surviving_edge_ids = {e.id for e in cleaned_graph.edges}
    assert "e1" in surviving_edge_ids
    assert "e2" not in surviving_edge_ids


def test_full_dashboard_firewall_gateway(session_registry):
    """Verify full validate_dashboard_payload purges all hallucinations and populates metrics."""
    firewall = CitationFirewall(session_registry)

    payload = DashboardPayload(
        session_id="test_sess_01",
        query="Agent orchestration",
        papers=session_registry.all_registered_papers(),
        claims=[
            Claim(id="c1", text="Valid claim 1", paper_id="openalex:W100", direction="improves"),
            Claim(id="c_fake", text="Hallucinated claim", paper_id="fake_paper_999", direction="improves")
        ],
        contradictions=[
            Contradiction(
                id="contra_1",
                claim_a_id="c1",
                claim_b_id="c_fake",  # references dropped claim
                rationale="Conflict with fake claim",
                supporting_paper_ids=["openalex:W100", "arxiv:2302.99999"]
            )
        ],
        gaps=[
            Gap(
                id="gap_1",
                method="Granite",
                untested_target="Domain X",
                supporting_paper_ids=["openalex:W100"],
                gap_score=0.75
            ),
            Gap(
                id="gap_fake",
                method="Granite",
                untested_target="Domain Y",
                supporting_paper_ids=["fake_paper_999"],
                gap_score=0.95
            )
        ],
        trends=[],
        directions=[],
        review=LiteratureReview(
            sections=[
                ReviewSection(id="s1", text="Valid synthesis sentence.", paper_ids=["openalex:W100"]),
                ReviewSection(id="s_fake", text="Fabricated sentence.", paper_ids=["fake_paper_999"])
            ]
        ),
        graph=GraphData(
            nodes=[
                GraphNode(id="openalex:W100", label="Real Paper", type="paper"),
                GraphNode(id="fake_paper_999", label="Fake Paper", type="paper"),
                GraphNode(id="c1", label="Real Claim", type="claim"),
                GraphNode(id="c_fake", label="Fake Claim", type="claim")
            ],
            edges=[
                GraphEdge(id="e1", source="openalex:W100", target="c1", relation="claims"),
                GraphEdge(id="e_fake", source="fake_paper_999", target="c_fake", relation="claims")
            ]
        ),
        firewall=FirewallReport()
    )

    clean_payload = firewall.validate_dashboard_payload(payload)

    # 1. Claims: c_fake must be dropped, c1 retained
    assert len(clean_payload.claims) == 1
    assert clean_payload.claims[0].id == "c1"

    # 2. Contradictions: contra_1 referenced c_fake (which was dropped), so it is blocked
    assert len(clean_payload.contradictions) == 0

    # 3. Gaps: gap_fake dropped, gap_1 retained
    assert len(clean_payload.gaps) == 1
    assert clean_payload.gaps[0].id == "gap_1"

    # 4. Review: s_fake dropped, s1 retained
    assert len(clean_payload.review.sections) == 1
    assert clean_payload.review.sections[0].id == "s1"

    # 5. Graph: only valid paper & valid claim survive, invalid edge dropped
    node_ids = {n.id for n in clean_payload.graph.nodes}
    assert node_ids == {"openalex:W100", "c1"}
    edge_ids = {e.id for e in clean_payload.graph.edges}
    assert edge_ids == {"e1"}

    # 6. Audit metrics: blocked count is > 0 and recorded in payload
    assert clean_payload.firewall.blocked_count > 0
    assert len(clean_payload.firewall.blocked_samples) > 0
    print(f"Total dropped hallucinated items: {clean_payload.firewall.blocked_count}")
