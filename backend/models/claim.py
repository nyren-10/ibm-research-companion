"""Claim data model representing atomic, structured empirical claims."""

from typing import Optional, Literal
from pydantic import BaseModel, Field


DirectionType = Literal["improves", "degrades", "no_effect"]
OriginType = Literal["literature", "user_pdf", "user_note", "user_chart"]


class Claim(BaseModel):
    """
    Structured Claim model extracted from a paper or multimodal user input.
    Must always trace back to a valid paper_id in the session paper registry.
    """
    id: str = Field(..., description="Unique claim identifier, e.g. 'claim_p1_01'")
    text: str = Field(..., description="Natural language statement of the claim")
    paper_id: str = Field(..., description="Foreign key to the source Paper id")
    evidence_snippet: Optional[str] = Field(default=None, description="Exact passage or quote supporting the claim")
    task: Optional[str] = Field(default=None, description="Normalized benchmark task, e.g. 'Image Classification'")
    method: Optional[str] = Field(default=None, description="Normalized model or method, e.g. 'LoRA', 'Granite-3.1'")
    dataset: Optional[str] = Field(default=None, description="Normalized benchmark dataset, e.g. 'MMLU', 'GSM8K'")
    metric: Optional[str] = Field(default=None, description="Performance metric, e.g. 'Accuracy', 'BLEU', 'Latency'")
    value: Optional[float] = Field(default=None, description="Reported quantitative score")
    direction: DirectionType = Field(default="no_effect", description="Observed performance impact")
    conditions: Optional[str] = Field(default=None, description="Experimental conditions, e.g. '5-shot, zero-shot'")
    origin: OriginType = Field(default="literature", description="Source origin of the claim")
    confidence: float = Field(default=1.0, ge=0.0, le=1.0, description="Extraction confidence score [0.0, 1.0]")
