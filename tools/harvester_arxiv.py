"""arXiv Academic Literature Harvester using Atom API and ElementTree."""

import time
import re
import logging
from typing import List, Optional
import xml.etree.ElementTree as ET
import requests

from backend.models.paper import Paper
from tools.cache import read_cache, write_cache

logger = logging.getLogger("HarvesterArxiv")

ARXIV_API_URL = "https://export.arxiv.org/api/query"
_LAST_ARXIV_CALL_TIME = 0.0

ATOM_NS = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}


def clean_arxiv_id(raw_id: str) -> str:
    """Normalize arXiv identifier by removing URL and version suffixes."""
    # Matches patterns like http://arxiv.org/abs/2301.00001v2 or 2301.00001v1
    match = re.search(r"(\d{4}\.\d{4,5})(v\d+)?", raw_id)
    if match:
        return match.group(1)
    # Fallback to last segment
    last_seg = raw_id.split("/")[-1]
    return re.sub(r"v\d+$", "", last_seg)


def search_arxiv(query: str, limit: int = 15, use_cache: bool = True) -> List[Paper]:
    """Search arXiv API with rate limiting and ElementTree XML parsing."""
    global _LAST_ARXIV_CALL_TIME

    if use_cache:
        cached = read_cache("arxiv", query)
        if cached:
            return [Paper(**item) for item in cached]

    # Polite rate limit: ensure at least 2.5 seconds between queries
    now = time.time()
    elapsed = now - _LAST_ARXIV_CALL_TIME
    if elapsed < 2.5:
        time.sleep(2.5 - elapsed)

    params = {
        "search_query": f"all:{query}",
        "start": 0,
        "max_results": min(limit, 30),
        "sortBy": "relevance",
        "sortOrder": "descending"
    }

    papers: List[Paper] = []
    try:
        _LAST_ARXIV_CALL_TIME = time.time()
        headers = {"User-Agent": "IBM-Hackathon-Research-Agent/1.0 (mailto:hackathon@example.com)"}
        response = requests.get(ARXIV_API_URL, params=params, headers=headers, timeout=15)
        
        if response.status_code == 200:
            root = ET.fromstring(response.content)
            entries = root.findall("atom:entry", ATOM_NS)

            for entry in entries:
                raw_id = entry.findtext("atom:id", default="", namespaces=ATOM_NS).strip()
                arxiv_id = clean_arxiv_id(raw_id)
                if not arxiv_id:
                    continue

                raw_title = entry.findtext("atom:title", default="Untitled", namespaces=ATOM_NS)
                title = " ".join(raw_title.split())  # Clean up whitespace and newlines

                raw_summary = entry.findtext("atom:summary", default="", namespaces=ATOM_NS)
                abstract = " ".join(raw_summary.split()) if raw_summary else None

                published = entry.findtext("atom:published", default="", namespaces=ATOM_NS)
                year = int(published[:4]) if len(published) >= 4 and published[:4].isdigit() else None

                authors = []
                for author_elem in entry.findall("atom:author", ATOM_NS):
                    name = author_elem.findtext("atom:name", default="", namespaces=ATOM_NS).strip()
                    if name:
                        authors.append(name)

                # Categories / topics
                topics = []
                for cat in entry.findall("atom:category", ATOM_NS):
                    term = cat.attrib.get("term")
                    if term:
                        topics.append(term)

                # DOI if present in arxiv extension
                doi = entry.findtext("arxiv:doi", default=None, namespaces=ATOM_NS)

                paper = Paper(
                    id=f"arxiv:{arxiv_id}",
                    doi=doi,
                    arxiv_id=arxiv_id,
                    openalex_id=None,
                    title=title,
                    authors=authors[:10],
                    year=year,
                    venue="arXiv",
                    abstract=abstract,
                    cited_by_count=0,
                    referenced_works=[],
                    concepts=topics[:5],
                    topics=topics[:5],
                    counts_by_year=[],
                    url=f"https://arxiv.org/abs/{arxiv_id}",
                    source_apis=["arxiv"]
                )
                papers.append(paper)

            if use_cache and papers:
                write_cache("arxiv", query, [p.model_dump() for p in papers])
        else:
            logger.warning(f"arXiv returned HTTP status {response.status_code}")

    except Exception as e:
        logger.error(f"Failed to query arXiv: {e}")

    return papers
