"""Disk cache manager for live academic API queries and responses."""

import os
import json
import hashlib
import logging
from typing import Optional, Any, Dict
from pathlib import Path

logger = logging.getLogger("DiskCache")

CACHE_DIR = Path(os.getenv("DATA_CACHE_DIR", "./data/cache"))
CACHE_DIR.mkdir(parents=True, exist_ok=True)


def get_cache_key(namespace: str, query: str) -> str:
    """Generate a deterministic SHA-256 hash key for a query string."""
    normalized = query.strip().lower()
    hashed = hashlib.sha256(f"{namespace}:{normalized}".encode("utf-8")).hexdigest()
    return f"{namespace}_{hashed}.json"


def read_cache(namespace: str, query: str) -> Optional[Any]:
    """Read cached JSON entry if present."""
    filename = get_cache_key(namespace, query)
    file_path = CACHE_DIR / filename
    if file_path.exists():
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                logger.info(f"[CACHE HIT] {namespace}: {query[:60]}")
                return json.load(f)
        except Exception as e:
            logger.warning(f"[CACHE READ ERROR] {file_path}: {e}")
    return None


def write_cache(namespace: str, query: str, data: Any) -> None:
    """Write data to disk cache."""
    filename = get_cache_key(namespace, query)
    file_path = CACHE_DIR / filename
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            logger.info(f"[CACHE STORED] {namespace}: {query[:60]}")
    except Exception as e:
        logger.warning(f"[CACHE WRITE ERROR] {file_path}: {e}")
