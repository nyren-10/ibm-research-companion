"""Finding models for empirical contradictions, research gaps, trends, and directions."""

from typing import List, Dict, Optional, Literal
from pydantic import BaseModel, Field


ConflictType = Literal["direction", "magnitude"]
NLILabel = Literal["contradiction", "neutral", "entailment"]


class Contradiction(BaseModel):
    """Empirical contradiction detected between two claims."""
    id: str = Field(..., description="Unique contradiction identifier")
    claim_a_id: str = Field(..., description="First conflicting claim ID")
    claim_b_id: str = Field(..., description="Second conflicting claim ID")
    shared_task: Optional[str] = Field(default=None, description="Shared task across both claims")
    shared_dataset: Optional[str] = Field(default=None, description="Shared dataset across both claims")
    shared_metric: Optional[str] = Field(default=None, description="Shared metric across both claims")
    conflict_type: ConflictType = Field(default="direction", description="Nature of divergence")
    nli_label: NLILabel = Field(default="contradiction", description="NLI judgment")
    rationale: str = Field(..., description="Deterministic or Granite-generated synthesis of why they conflict")
    supporting_paper_ids: List[str] = Field(default_factory=list, description="Paper IDs referenced by both claims")
    supporting_claim_ids: List[str] = Field(default_factory=list, description="Claim IDs supporting this finding")


class Gap(BaseModel):
    """Method x Task matrix gap where neighboring cells indicate a high-value opportunity."""
    id: str = Field(..., description="Unique gap identifier")
    method: str = Field(..., description="Method under evaluation")
    untested_target: str = Field(..., description="Untested target task or dataset domain")
    neighbor_evidence_count: int = Field(default=0, ge=0, description="Count of dense row/column neighbor findings")
    supporting_paper_ids: List[str] = Field(default_factory=list, description="IDs of papers establishing the neighbors")
    supporting_claim_ids: List[str] = Field(default_factory=list, description="IDs of claims establishing the neighbors")
    gap_score: float = Field(default=0.0, ge=0.0, description="Quantitative opportunity score")


class Direction(BaseModel):
    """High-value future research direction computed with transparent scoring."""
    id: str = Field(..., description="Unique direction identifier")
    title: str = Field(..., description="Concise statement of the direction")
    score_breakdown: Dict[str, float] = Field(
        default_factory=dict,
        description="Transparent breakdown e.g. {'velocity': 0.85, 'gap_score': 0.90, 'recency': 0.95, 'composite': 0.90}"
    )
    rationale: str = Field(..., description="Granite-composed technical justification")
    supporting_paper_ids: List[str] = Field(default_factory=list, description="Validated supporting paper IDs")
    supporting_claim_ids: List[str] = Field(default_factory=list, description="Validated supporting claim IDs")


class Trend(BaseModel):
    """Emerging or declining research trend computed over historical and recent publication counts."""
    id: str = Field(..., description="Unique trend identifier")
    topic: str = Field(..., description="Topic or concept name")
    yearly_counts: Dict[str, int] = Field(default_factory=dict, description="Year -> publication count mapping")
    velocity: float = Field(default=0.0, description="Rate of growth over recent 2-3 year window")
    supporting_paper_ids: List[str] = Field(default_factory=list, description="Representative paper IDs for the trend")
