"""Graph models for Cytoscape.js citation networks and claim knowledge graphs."""

from typing import List, Dict, Any, Optional, Literal
from pydantic import BaseModel, Field


NodeType = Literal["paper", "claim", "topic", "method", "dataset", "finding"]


class GraphNode(BaseModel):
    """Node in the citation network or claim knowledge graph."""
    id: str = Field(..., description="Unique node ID")
    label: str = Field(..., description="Display label for the node")
    type: NodeType = Field(default="paper", description="Node category")
    year: Optional[int] = Field(default=None, description="Publication year (for papers)")
    citations: Optional[int] = Field(default=None, description="Citation count (for papers)")
    paper_id: Optional[str] = Field(default=None, description="Source paper ID if node is a claim or finding")
    data: Dict[str, Any] = Field(default_factory=dict, description="Custom payload for Cytoscape rendering")


class GraphEdge(BaseModel):
    """Directed or undirected edge in the graph."""
    id: str = Field(..., description="Unique edge identifier")
    source: str = Field(..., description="Source node ID")
    target: str = Field(..., description="Target node ID")
    relation: str = Field(..., description="Relation label e.g. 'cites', 'contradicts', 'supports', 'claims'")
    weight: Optional[float] = Field(default=1.0, description="Edge weight / visual thickness")
    data: Dict[str, Any] = Field(default_factory=dict, description="Custom payload for Cytoscape edge styling")


class GraphData(BaseModel):
    """Complete graph payload for Cytoscape visualization."""
    nodes: List[GraphNode] = Field(default_factory=list)
    edges: List[GraphEdge] = Field(default_factory=list)
