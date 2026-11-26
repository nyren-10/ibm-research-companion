"""Citation Firewall - Enforces Zero Hallucinated Papers Rule.

Every claim, finding, review sentence, graph node, and edge must strictly trace
to a verified Paper registered in the current session from live academic APIs.
Fabricated or ungrounded entries are immediately dropped, logged, and counted
for transparency in the UI.
"""

import logging
from typing import List, Dict, Any, Optional, Set, Tuple
from datetime import datetime, timezone

from backend.models.paper import Paper
from backend.models.claim import Claim
from backend.models.findings import Contradiction, Gap, Direction, Trend
from backend.models.graph import GraphData, GraphNode, GraphEdge
from backend.models.dashboard import ReviewSection, LiteratureReview, DashboardPayload, FirewallReport
from backend.security.registry import SessionPaperRegistry

logger = logging.getLogger("CitationFirewall")


class CitationFirewall:
    """
    Provenance gatekeeper for all agent and LLM-generated output payloads.
    Validates outgoing data against the SessionPaperRegistry.
    """

    def __init__(self, registry: SessionPaperRegistry):
        self.registry: SessionPaperRegistry = registry
        self.blocked_count: int = 0
        self.blocked_samples: List[Dict[str, Any]] = []

    def _record_blocked(self, entity_type: str, entity_id: str, reason: str, details: Dict[str, Any]) -> None:
        """Log and track a dropped entity."""
        self.blocked_count += 1
        entry = {
            "entity_type": entity_type,
            "entity_id": entity_id,
            "reason": reason,
            "details": details,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        logger.warning(
            f"[FIREWALL BLOCKED] Type: {entity_type} | ID: {entity_id} | Reason: {reason} | Details: {details}"
        )
        # Retain last 50 sample logs for UI inspection
        if len(self.blocked_samples) < 50:
            self.blocked_samples.append(entry)

    def validate_claim(self, claim: Claim) -> Optional[Claim]:
        """
        Validate a claim against the paper registry.
        Claims referencing unverified papers are dropped.
        """
        if not self.registry.is_registered(claim.paper_id):
            self._record_blocked(
                entity_type="claim",
                entity_id=claim.id,
                reason="Unregistered source paper ID",
                details={"paper_id": claim.paper_id, "claim_text": claim.text[:120]}
            )
            return None
        return claim

    def validate_claims(self, claims: List[Claim]) -> Tuple[List[Claim], Set[str]]:
        """Validate a list of claims, returning the valid claims and set of valid claim IDs."""
        valid_claims: List[Claim] = []
        valid_ids: Set[str] = set()
        for c in claims:
            checked = self.validate_claim(c)
            if checked is not None:
                valid_claims.append(checked)
                valid_ids.add(checked.id)
        return valid_claims, valid_ids

    def validate_contradiction(
        self,
        contradiction: Contradiction,
        valid_claim_ids: Optional[Set[str]] = None
    ) -> Optional[Contradiction]:
        """
        Validate an empirical contradiction.
        Both claims and all supporting papers must exist in the verified registry.
        """
        # Validate supporting papers
        unregistered_papers = [
            pid for pid in contradiction.supporting_paper_ids
            if not self.registry.is_registered(pid)
        ]
        if unregistered_papers:
            self._record_blocked(
                entity_type="contradiction",
                entity_id=contradiction.id,
                reason="Contradiction references unregistered papers",
                details={
                    "unregistered_papers": unregistered_papers,
                    "claim_a_id": contradiction.claim_a_id,
                    "claim_b_id": contradiction.claim_b_id
                }
            )
            return None

        # If valid_claim_ids set is provided, ensure referenced claims are valid
        if valid_claim_ids is not None:
            if contradiction.claim_a_id not in valid_claim_ids or contradiction.claim_b_id not in valid_claim_ids:
                self._record_blocked(
                    entity_type="contradiction",
                    entity_id=contradiction.id,
                    reason="Contradiction references dropped or unverified claims",
                    details={
                        "claim_a_id": contradiction.claim_a_id,
                        "claim_b_id": contradiction.claim_b_id
                    }
                )
                return None

        return contradiction

    def validate_gap(self, gap: Gap) -> Optional[Gap]:
        """
        Validate a research gap.
        All supporting papers must be registered. If any fabricated paper is cited,
        the gap is dropped to prevent ungrounded hypothesis injection.
        """
        unregistered = [pid for pid in gap.supporting_paper_ids if not self.registry.is_registered(pid)]
        if unregistered:
            self._record_blocked(
                entity_type="gap",
                entity_id=gap.id,
                reason="Gap cites unregistered supporting papers",
                details={"unregistered_papers": unregistered, "method": gap.method, "target": gap.untested_target}
            )
            return None
        return gap

    def validate_direction(self, direction: Direction) -> Optional[Direction]:
        """
        Validate a future research direction.
        Must be grounded in verified papers.
        """
        unregistered = [pid for pid in direction.supporting_paper_ids if not self.registry.is_registered(pid)]
        if unregistered:
            self._record_blocked(
                entity_type="direction",
                entity_id=direction.id,
                reason="Direction cites unregistered papers",
                details={"unregistered_papers": unregistered, "title": direction.title}
            )
            return None
        return direction

    def validate_trend(self, trend: Trend) -> Optional[Trend]:
        """Validate a trend finding."""
        unregistered = [pid for pid in trend.supporting_paper_ids if not self.registry.is_registered(pid)]
        if unregistered:
            self._record_blocked(
                entity_type="trend",
                entity_id=trend.id,
                reason="Trend cites unregistered papers",
                details={"unregistered_papers": unregistered, "topic": trend.topic}
            )
            return None
        return trend

    def validate_review_section(self, section: ReviewSection) -> Optional[ReviewSection]:
        """
        Validate a literature review section.
        Filter out invalid paper IDs. If all supporting papers were fabricated, drop the section.
        """
        valid_pids = [pid for pid in section.paper_ids if self.registry.is_registered(pid)]
        dropped_pids = [pid for pid in section.paper_ids if not self.registry.is_registered(pid)]

        if dropped_pids:
            self._record_blocked(
                entity_type="review_section",
                entity_id=section.id or "review_sentence",
                reason="Review section referenced unregistered papers",
                details={"dropped_papers": dropped_pids, "sentence_preview": section.text[:100]}
            )

        # If section had paper citations and ALL of them were fabricated, drop the section entirely
        if section.paper_ids and not valid_pids:
            return None

        # Return section with only verified paper IDs retained
        cleaned_section = section.model_copy(update={"paper_ids": valid_pids})
        return cleaned_section

    def validate_graph(self, graph: GraphData, valid_claim_ids: Set[str]) -> GraphData:
        """
        Validate Cytoscape graph nodes and edges.
        Any paper node not registered in the session registry is removed.
        Any claim node referencing a dropped claim is removed.
        Edges with missing endpoints are pruned.
        """
        valid_nodes: List[GraphNode] = []
        valid_node_ids: Set[str] = set()

        for node in graph.nodes:
            if node.type == "paper":
                if not self.registry.is_registered(node.id):
                    self._record_blocked(
                        entity_type="graph_node",
                        entity_id=node.id,
                        reason="Unregistered paper node in citation graph",
                        details={"label": node.label}
                    )
                    continue
            elif node.type == "claim":
                if node.id not in valid_claim_ids:
                    self._record_blocked(
                        entity_type="graph_node",
                        entity_id=node.id,
                        reason="Claim node points to dropped claim",
                        details={"label": node.label}
                    )
                    continue

            valid_nodes.append(node)
            valid_node_ids.add(node.id)

        # Filter edges to only connect preserved nodes
        valid_edges: List[GraphEdge] = []
        for edge in graph.edges:
            if edge.source in valid_node_ids and edge.target in valid_node_ids:
                valid_edges.append(edge)
            else:
                self._record_blocked(
                    entity_type="graph_edge",
                    entity_id=edge.id,
                    reason="Graph edge connects to dropped node",
                    details={"source": edge.source, "target": edge.target, "relation": edge.relation}
                )

        return GraphData(nodes=valid_nodes, edges=valid_edges)

    def validate_dashboard_payload(self, payload: DashboardPayload) -> DashboardPayload:
        """
        Full-payload firewall gateway.
        Validates and filters all outgoing components before rendering or sending to client.
        """
        # 1. Validate and filter claims
        valid_claims, valid_claim_ids = self.validate_claims(payload.claims)

        # 2. Validate findings
        valid_contradictions = [
            c for c in (self.validate_contradiction(item, valid_claim_ids) for item in payload.contradictions)
            if c is not None
        ]
        valid_gaps = [
            g for g in (self.validate_gap(item) for item in payload.gaps)
            if g is not None
        ]
        valid_trends = [
            t for t in (self.validate_trend(item) for item in payload.trends)
            if t is not None
        ]
        valid_directions = [
            d for d in (self.validate_direction(item) for item in payload.directions)
            if d is not None
        ]

        # 3. Validate review sections
        valid_sections = [
            s for s in (self.validate_review_section(sec) for sec in payload.review.sections)
            if s is not None
        ]
        cleaned_review = payload.review.model_copy(update={"sections": valid_sections})

        # 4. Validate graph
        cleaned_graph = self.validate_graph(payload.graph, valid_claim_ids)

        # 5. Build firewall metrics report
        firewall_report = FirewallReport(
            blocked_count=self.blocked_count,
            blocked_samples=list(self.blocked_samples)
        )

        return DashboardPayload(
            session_id=payload.session_id,
            query=payload.query,
            papers=list(self.registry.all_registered_papers()),
            claims=valid_claims,
            contradictions=valid_contradictions,
            gaps=valid_gaps,
            trends=valid_trends,
            directions=valid_directions,
            review=cleaned_review,
            graph=cleaned_graph,
            firewall=firewall_report
        )

    def get_report(self) -> FirewallReport:
        """Retrieve current firewall audit report."""
        return FirewallReport(
            blocked_count=self.blocked_count,
            blocked_samples=list(self.blocked_samples)
        )
