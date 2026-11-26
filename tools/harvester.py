"""Unified Academic Literature Harvester Tool."""

import logging
from typing import List, Optional

from backend.models.paper import Paper
from tools.harvester_openalex import search_openalex
from tools.harvester_arxiv import search_arxiv
from tools.harvester_semantic_scholar import search_semantic_scholar
from tools.dedupe import merge_and_dedupe

logger = logging.getLogger("Harvester")


def harvest_literature(query: str, limit: int = 15, use_cache: bool = True) -> List[Paper]:
    """
    Query live academic providers (OpenAlex, arXiv, Semantic Scholar),
    deduplicate, and merge into canonical Paper entities.
    """
    logger.info(f"Starting literature harvest for query: '{query}' (limit={limit})")
    
    collected_papers: List[Paper] = []

    # 1. Harvest OpenAlex
    try:
        oa_papers = search_openalex(query, limit=limit, use_cache=use_cache)
        logger.info(f"Retrieved {len(oa_papers)} papers from OpenAlex")
        collected_papers.extend(oa_papers)
    except Exception as e:
        logger.error(f"OpenAlex harvest failed: {e}")

    # 2. Harvest arXiv
    try:
        arxiv_papers = search_arxiv(query, limit=limit, use_cache=use_cache)
        logger.info(f"Retrieved {len(arxiv_papers)} papers from arXiv")
        collected_papers.extend(arxiv_papers)
    except Exception as e:
        logger.error(f"arXiv harvest failed: {e}")

    # 3. Harvest Semantic Scholar (Optional)
    try:
        s2_papers = search_semantic_scholar(query, limit=limit, use_cache=use_cache)
        if s2_papers:
            logger.info(f"Retrieved {len(s2_papers)} papers from Semantic Scholar")
            collected_papers.extend(s2_papers)
    except Exception as e:
        logger.warning(f"Semantic Scholar harvest error: {e}")

    # 4. Deduplicate and merge
    canonical_papers = merge_and_dedupe(collected_papers)
    logger.info(f"Harvest complete: {len(canonical_papers)} canonical papers ready for analysis.")
    return canonical_papers
