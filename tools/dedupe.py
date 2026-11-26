"""Literature deduplication and merging tool."""

import re
import logging
from typing import List, Dict, Optional, Tuple
from backend.models.paper import Paper, YearCitationCount

logger = logging.getLogger("Deduplicator")


def normalize_title(title: str) -> str:
    """Normalize paper title for fuzzy exact matching."""
    cleaned = re.sub(r"[^a-zA-Z0-9\s]", "", title.lower())
    return " ".join(cleaned.split())


def normalize_doi(doi: Optional[str]) -> Optional[str]:
    """Clean and normalize DOI."""
    if not doi:
        return None
    val = doi.strip().lower()
    for prefix in ("https://doi.org/", "http://doi.org/", "doi:"):
        if val.startswith(prefix):
            val = val[len(prefix):]
    return val.strip() or None


def normalize_arxiv(arxiv_id: Optional[str]) -> Optional[str]:
    """Normalize arXiv identifier."""
    if not arxiv_id:
        return None
    val = arxiv_id.strip().lower()
    # Strip versions e.g. 2301.00001v2 -> 2301.00001
    val = re.sub(r"v\d+$", "", val)
    return val or None


def merge_two_papers(target: Paper, incoming: Paper) -> Paper:
    """Merge incoming paper into target paper, consolidating metadata."""
    # Source APIs
    merged_sources = list(dict.fromkeys(target.source_apis + incoming.source_apis))

    # Identifiers
    doi = target.doi or incoming.doi
    arxiv_id = target.arxiv_id or incoming.arxiv_id
    openalex_id = target.openalex_id or incoming.openalex_id

    # Abstract (prefer longer, richer abstract)
    abstract = target.abstract
    if incoming.abstract and (not abstract or len(incoming.abstract) > len(abstract)):
        abstract = incoming.abstract

    # Title (prefer longer non-empty)
    title = target.title
    if incoming.title and len(incoming.title) > len(title):
        title = incoming.title

    # Authors union
    authors = list(dict.fromkeys(target.authors + incoming.authors))

    # Topics and concepts
    topics = list(dict.fromkeys(target.topics + incoming.topics))
    concepts = list(dict.fromkeys(target.concepts + incoming.concepts))

    # Year (earliest non-null year if differing)
    year = target.year
    if incoming.year and (not year or incoming.year < year):
        year = incoming.year

    # Venue
    venue = target.venue or incoming.venue

    # Citation counts
    cited_by_count = max(target.cited_by_count, incoming.cited_by_count)

    # Counts by year
    year_map: Dict[int, int] = {c.year: c.cited_by_count for c in target.counts_by_year}
    for c in incoming.counts_by_year:
        year_map[c.year] = max(year_map.get(c.year, 0), c.cited_by_count)
    counts_by_year = [YearCitationCount(year=y, cited_by_count=cnt) for y, cnt in sorted(year_map.items())]

    # Referenced works
    referenced_works = list(dict.fromkeys(target.referenced_works + incoming.referenced_works))

    # URL
    url = target.url or incoming.url

    return Paper(
        id=target.id,
        doi=doi,
        arxiv_id=arxiv_id,
        openalex_id=openalex_id,
        title=title,
        authors=authors,
        year=year,
        venue=venue,
        abstract=abstract,
        cited_by_count=cited_by_count,
        referenced_works=referenced_works,
        concepts=concepts,
        topics=topics,
        counts_by_year=counts_by_year,
        url=url,
        source_apis=merged_sources
    )


def merge_and_dedupe(papers: List[Paper]) -> List[Paper]:
    """
    Deduplicate and fuse academic papers across multiple sources:
    1. Deduplicate by DOI
    2. Deduplicate by arXiv ID
    3. Deduplicate by normalized Title
    """
    if not papers:
        return []

    unique_papers: List[Paper] = []
    doi_index: Dict[str, int] = {}
    arxiv_index: Dict[str, int] = {}
    title_index: Dict[str, int] = {}

    for paper in papers:
        c_doi = normalize_doi(paper.doi)
        c_arxiv = normalize_arxiv(paper.arxiv_id)
        c_title = normalize_title(paper.title) if paper.title else None

        existing_idx: Optional[int] = None

        # 1. Match by DOI
        if c_doi and c_doi in doi_index:
            existing_idx = doi_index[c_doi]
        # 2. Match by arXiv ID
        elif c_arxiv and c_arxiv in arxiv_index:
            existing_idx = arxiv_index[c_arxiv]
        # 3. Match by normalized Title
        elif c_title and len(c_title) > 15 and c_title in title_index:
            existing_idx = title_index[c_title]

        if existing_idx is not None:
            # Merge into existing paper
            merged = merge_two_papers(unique_papers[existing_idx], paper)
            unique_papers[existing_idx] = merged
            
            # Re-index
            if c_doi:
                doi_index[c_doi] = existing_idx
            if c_arxiv:
                arxiv_index[c_arxiv] = existing_idx
            if c_title:
                title_index[c_title] = existing_idx
        else:
            # New unique paper
            new_idx = len(unique_papers)
            unique_papers.append(paper)
            if c_doi:
                doi_index[c_doi] = new_idx
            if c_arxiv:
                arxiv_index[c_arxiv] = new_idx
            if c_title:
                title_index[c_title] = new_idx

    logger.info(f"Deduplicated {len(papers)} papers down to {len(unique_papers)} unique canonical works.")
    return unique_papers
