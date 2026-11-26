"""Dashboard and Literature Review contract models."""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

from backend.models.paper import Paper
from backend.models.claim import Claim
from backend.models.findings import Contradiction, Gap, Direction, Trend
from backend.models.graph import GraphData


class ReviewSection(BaseModel):
    """
    Sentence or paragraph in the synthesized literature review.
    Every sentence must carry the exact claim IDs and paper IDs backing it.
    """
    id: Optional[str] = Field(default=None, description="Section or sentence identifier")
    heading: Optional[str] = Field(default=None, description="Subheading if applicable")
    text: str = Field(..., description="Prose text with no hallucinated statements")
    claim_ids: List[str] = Field(default_factory=list, description="Claim IDs supporting this sentence/section")
    paper_ids: List[str] = Field(default_factory=list, description="Paper IDs supporting this sentence/section")


class LiteratureReview(BaseModel):
    """Structured literature review composed by Granite Orchestrator."""
    title: str = Field(default="Literature Review & Synthesis", description="Review title")
    summary: Optional[str] = Field(default=None, description="High-level executive summary")
    sections: List[ReviewSection] = Field(default_factory=list, description="Sentence-level verified sections")


class FirewallReport(BaseModel):
    """Metrics from backend citation firewall validation."""
    blocked_count: int = Field(default=0, ge=0, description="Total hallucinated/unregistered items dropped")
    blocked_samples: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Samples of dropped entities with reasons (never rendered to UI)"
    )


class DashboardPayload(BaseModel):
    """
    Canonical Dashboard payload as defined in Section 6.
    All outgoing items must pass through the Citation Firewall before delivery.
    """
    session_id: str = Field(..., description="Unique research session identifier")
    query: Optional[str] = Field(default=None, description="Initial research query")
    papers: List[Paper] = Field(default_factory=list, description="Retrieved and verified papers")
    claims: List[Claim] = Field(default_factory=list, description="Extracted empirical claims")
    contradictions: List[Contradiction] = Field(default_factory=list, description="Detected empirical contradictions")
    gaps: List[Gap] = Field(default_factory=list, description="Method x Task matrix gaps")
    trends: List[Trend] = Field(default_factory=list, description="Emerging research trends")
    directions: List[Direction] = Field(default_factory=list, description="Ranked research directions")
    review: LiteratureReview = Field(default_factory=LiteratureReview, description="Sentence-level tagged review")
    graph: GraphData = Field(default_factory=GraphData, description="Cytoscape graph payload")
    firewall: FirewallReport = Field(default_factory=FirewallReport, description="Firewall audit metrics")
