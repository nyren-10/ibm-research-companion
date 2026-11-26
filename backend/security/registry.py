"""Session-scoped Paper Registry for Live Literature Provenance."""

import logging
from typing import Dict, Set, Optional, List, Sequence
from backend.models.paper import Paper

logger = logging.getLogger(__name__)


def normalize_id(raw_id: Optional[str]) -> Optional[str]:
    """Normalize paper IDs, DOIs, and arXiv identifiers for robust lookup."""
    if not raw_id:
        return None
    val = raw_id.strip()
    # Normalize DOI prefixes e.g. https://doi.org/10.1234/5 -> 10.1234/5
    for prefix in ("https://doi.org/", "http://doi.org/", "doi:"):
        if val.lower().startswith(prefix):
            val = val[len(prefix):].strip()
    # Normalize arXiv prefixes e.g. arxiv:2301.00001 -> 2301.00001
    for prefix in ("https://arxiv.org/abs/", "http://arxiv.org/abs/", "arxiv:"):
        if val.lower().startswith(prefix):
            val = val[len(prefix):].strip()
    return val.lower()


class SessionPaperRegistry:
    """
    Session-level registry of genuine academic papers retrieved from live APIs.
    Acts as the ground truth boundary for the Citation Firewall.
    """

    def __init__(self, session_id: str):
        self.session_id: str = session_id
        self._papers_by_id: Dict[str, Paper] = {}
        # Secondary lookup sets for fast cross-referencing
        self._registered_aliases: Set[str] = set()

    def register_paper(self, paper: Paper) -> None:
        """Register a single paper into the session registry."""
        self._papers_by_id[paper.id] = paper
        
        # Register main ID and aliases
        for raw in (paper.id, paper.doi, paper.arxiv_id, paper.openalex_id):
            if raw:
                self._registered_aliases.add(raw)
                norm = normalize_id(raw)
                if norm:
                    self._registered_aliases.add(norm)

    def register_papers(self, papers: Sequence[Paper]) -> int:
        """Register multiple papers and return the count of newly registered items."""
        count_before = len(self._papers_by_id)
        for p in papers:
            self.register_paper(p)
        return len(self._papers_by_id) - count_before

    def is_registered(self, paper_id: Optional[str]) -> bool:
        """Check if an ID, DOI, or arXiv string belongs to a retrieved paper."""
        if not paper_id:
            return False
        if paper_id in self._papers_by_id:
            return True
        if paper_id in self._registered_aliases:
            return True
        norm = normalize_id(paper_id)
        return norm is not None and norm in self._registered_aliases

    def get_paper(self, paper_id: str) -> Optional[Paper]:
        """Retrieve a registered Paper by ID or alias."""
        if paper_id in self._papers_by_id:
            return self._papers_by_id[paper_id]
        norm = normalize_id(paper_id)
        for p in self._papers_by_id.values():
            if normalize_id(p.id) == norm or normalize_id(p.doi) == norm or normalize_id(p.arxiv_id) == norm:
                return p
        return None

    def all_registered_ids(self) -> Set[str]:
        """Return all primary paper IDs in the registry."""
        return set(self._papers_by_id.keys())

    def all_registered_papers(self) -> List[Paper]:
        """Return all registered Paper objects."""
        return list(self._papers_by_id.values())

    def count(self) -> int:
        """Total number of verified papers in the session registry."""
        return len(self._papers_by_id)
