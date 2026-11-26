"""OpenAlex Academic Literature Harvester."""

import os
import time
import logging
from typing import List, Dict, Any, Optional
import requests

from backend.models.paper import Paper, YearCitationCount
from tools.cache import read_cache, write_cache

logger = logging.getLogger("HarvesterOpenAlex")

OPENALEX_API_URL = "https://api.openalex.org/works"
DEFAULT_MAILTO = os.getenv("OPENALEX_MAILTO", "research-agent-hackathon@example.com")


def reconstruct_abstract(inverted_index: Optional[Dict[str, List[int]]]) -> Optional[str]:
    """Reconstruct plain abstract text from OpenAlex's abstract_inverted_index."""
    if not inverted_index:
        return None
    try:
        word_positions = []
        for word, positions in inverted_index.items():
            for pos in positions:
                word_positions.append((pos, word))
        word_positions.sort(key=lambda x: x[0])
        return " ".join(word for _, word in word_positions)
    except Exception as e:
        logger.warning(f"Error reconstructing abstract from inverted index: {e}")
        return None


def search_openalex(
    query: str,
    limit: int = 15,
    mailto: str = DEFAULT_MAILTO,
    use_cache: bool = True
) -> List[Paper]:
    """Search OpenAlex works API with polite pool mailto and inverted index reconstruction."""
    if use_cache:
        cached = read_cache("openalex", query)
        if cached:
            return [Paper(**item) for item in cached]

    params = {
        "search": query,
        "per_page": min(limit, 50),
        "mailto": mailto,
        "sort": "cited_by_count:desc"
    }

    papers: List[Paper] = []
    try:
        response = requests.get(OPENALEX_API_URL, params=params, timeout=12)
        if response.status_code == 200:
            data = response.json()
            results = data.get("results", [])
            for item in results:
                raw_id = item.get("id", "")
                openalex_id = raw_id.split("/")[-1] if "/" in raw_id else raw_id
                
                # Clean DOI
                raw_doi = item.get("doi")
                doi = raw_doi.replace("https://doi.org/", "") if raw_doi else None

                # Extract authors
                authors = []
                for auth in item.get("authorships", []):
                    author_name = auth.get("author", {}).get("display_name")
                    if author_name:
                        authors.append(author_name)

                # Reconstruct abstract
                abstract = reconstruct_abstract(item.get("abstract_inverted_index"))

                # Extract concepts/topics
                concepts = [c.get("display_name", "") for c in item.get("concepts", []) if c.get("display_name")]
                topics = [t.get("display_name", "") for t in item.get("topics", []) if t.get("display_name")]
                if not topics and concepts:
                    topics = concepts[:5]

                # Extract yearly citation counts
                counts_by_year = [
                    YearCitationCount(
                        year=cy.get("year", 0),
                        cited_by_count=cy.get("cited_by_count", 0)
                    )
                    for cy in item.get("counts_by_year", [])
                    if cy.get("year")
                ]

                # Referenced works IDs
                ref_works = [rw.split("/")[-1] for rw in item.get("referenced_works", [])]

                paper = Paper(
                    id=f"openalex:{openalex_id}",
                    doi=doi,
                    arxiv_id=None,
                    openalex_id=openalex_id,
                    title=item.get("title") or item.get("display_name") or "Untitled",
                    authors=authors[:10],
                    year=item.get("publication_year"),
                    venue=item.get("primary_location", {}).get("source", {}).get("display_name") if item.get("primary_location") and item.get("primary_location").get("source") else None,
                    abstract=abstract,
                    cited_by_count=item.get("cited_by_count") or 0,
                    referenced_works=ref_works[:50],
                    concepts=concepts[:8],
                    topics=topics[:8],
                    counts_by_year=counts_by_year,
                    url=item.get("doi") or item.get("primary_location", {}).get("landing_page_url"),
                    source_apis=["openalex"]
                )
                papers.append(paper)

            if use_cache and papers:
                write_cache("openalex", query, [p.model_dump() for p in papers])
        else:
            logger.warning(f"OpenAlex returned HTTP status {response.status_code}")

    except Exception as e:
        logger.error(f"Failed to query OpenAlex: {e}")

    return papers
