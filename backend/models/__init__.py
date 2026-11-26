"""Canonical Core Data Models (Single Source of Truth)."""

from backend.models.paper import Paper, YearCitationCount
from backend.models.claim import Claim, DirectionType, OriginType
from backend.models.findings import (
    Contradiction,
    Gap,
    Direction,
    Trend,
    ConflictType,
    NLILabel,
)
from backend.models.graph import GraphNode, GraphEdge, GraphData, NodeType
from backend.models.dashboard import (
    ReviewSection,
    LiteratureReview,
    FirewallReport,
    DashboardPayload,
)

__all__ = [
    "Paper",
    "YearCitationCount",
    "Claim",
    "DirectionType",
    "OriginType",
    "Contradiction",
    "Gap",
    "Direction",
    "Trend",
    "ConflictType",
    "NLILabel",
    "GraphNode",
    "GraphEdge",
    "GraphData",
    "NodeType",
    "ReviewSection",
    "LiteratureReview",
    "FirewallReport",
    "DashboardPayload",
]
