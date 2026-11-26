"""Semantic Scholar literature harvester (Optional provider)."""

import os
import logging
from typing import List
import requests

from backend.models.paper import Paper
from tools.cache import read_cache, write_cache

logger = logging.getLogger("HarvesterSemanticScholar")

S2_API_URL = "https://api.semanticscholar.org/graph/v1/paper/search"


def search_semantic_scholar(query: str, limit: int = 10, use_cache: bool = True) -> List[Paper]:
    """Search Semantic Scholar API if API key is provided, or skip gracefully."""
    api_key = os.getenv("SEMANTIC_SCHOLAR_API_KEY")
    if not api_key:
        logger.info("[SemanticScholar] No API key configured; skipping gracefully.")
        return []

    if use_cache:
        cached = read_cache("semanticscholar", query)
        if cached:
            return [Paper(**item) for item in cached]

    headers = {"x-api-key": api_key}
    params = {
        "query": query,
        "limit": min(limit, 20),
        "fields": "title,abstract,authors,year,citationCount,externalIds,venue"
    }

    papers: List[Paper] = []
    try:
        response = requests.get(S2_API_URL, params=params, headers=headers, timeout=10)
        if response.status_code == 200:
            data = response.json()
            for item in data.get("data", []):
                s2_id = item.get("paperId")
                ext_ids = item.get("externalIds", {})
                doi = ext_ids.get("DOI")
                arxiv_id = ext_ids.get("ArXiv")

                authors = [a.get("name") for a in item.get("authors", []) if a.get("name")]

                paper = Paper(
                    id=f"s2:{s2_id}",
                    doi=doi,
                    arxiv_id=arxiv_id,
                    openalex_id=None,
                    title=item.get("title") or "Untitled",
                    authors=authors[:10],
                    year=item.get("year"),
                    venue=item.get("venue"),
                    abstract=item.get("abstract"),
                    cited_by_count=item.get("citationCount") or 0,
                    referenced_works=[],
                    concepts=[],
                    topics=[],
                    counts_by_year=[],
                    url=f"https://www.semanticscholar.org/paper/{s2_id}" if s2_id else None,
                    source_apis=["semantic_scholar"]
                )
                papers.append(paper)

            if use_cache and papers:
                write_cache("semanticscholar", query, [p.model_dump() for p in papers])
        else:
            logger.warning(f"Semantic Scholar returned status {response.status_code}; continuing without S2.")
    except Exception as e:
        logger.warning(f"Semantic Scholar search skipped due to exception: {e}")

    return papers
