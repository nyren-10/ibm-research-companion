"""Pre-warm academic literature cache for hackathon demo topics."""

import sys
import logging
from pathlib import Path

# Ensure workspace root is in python path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tools.harvester import harvest_literature
from backend.main import DEMO_TOPICS

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("Prewarmer")


def prewarm_all_demo_topics():
    logger.info(f"Starting cache pre-warming for {len(DEMO_TOPICS)} demo topics...")
    for idx, topic in enumerate(DEMO_TOPICS, 1):
        q = topic["query"]
        logger.info(f"[{idx}/{len(DEMO_TOPICS)}] Pre-warming query: '{q}'")
        try:
            papers = harvest_literature(query=q, limit=14, use_cache=True)
            logger.info(f"Successfully cached {len(papers)} papers for: {topic['title']}")
        except Exception as e:
            logger.warning(f"Error pre-warming {q}: {e}")
    logger.info("Pre-warming complete. Demo queries will resolve with instant sub-second response.")


if __name__ == "__main__":
    prewarm_all_demo_topics()
