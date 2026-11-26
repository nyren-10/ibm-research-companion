"""Structured Claim Extraction Tool.

Extracts empirical claims (task, method, dataset, metric, value, direction, evidence)
from paper abstracts, full text, or user input. Employs deterministic parsing
with optional Granite LLM synthesis.
"""

import re
import uuid
import logging
from typing import List, Optional, Dict, Any

from backend.models.claim import Claim, DirectionType, OriginType
from backend.models.paper import Paper

logger = logging.getLogger("ClaimExtractor")

# Known benchmark datasets & tasks common in AI/ML literature
KNOWN_DATASETS = [
    "MMLU", "GSM8K", "HumanEval", "MATH", "ARC", "HellaSwag", "MS-MARCO",
    "TriviaQA", "Natural Questions", "NQ", "ImageNet", "SQuAD", "GLUE",
    "SuperGLUE", "BEIR", "HotpotQA", "MBPP", "DROP", "WMT14"
]

KNOWN_METRICS = [
    "Accuracy", "Acc", "F1", "Recall@20", "Recall@10", "Recall", "BLEU",
    "ROUGE-1", "ROUGE-L", "ROUGE", "Exact Match", "EM", "Latency",
    "Pass@1", "Pass@10", "Throughput", "Perplexity", "PPL", "MRR@10"
]

IMPROVE_TERMS = ["improves", "outperforms", "exceeds", "beats", "boosts", "superior to", "higher", "gains", "surpasses"]
DEGRADE_TERMS = ["degrades", "underperforms", "inferior", "worse", "drops", "decreases", "regresses", "falls short"]


def extract_claims_heuristic(
    text: str,
    paper_id: str,
    origin: OriginType = "literature"
) -> List[Claim]:
    """
    Deterministic rule-based empirical claim extractor.
    Scans text for (method, dataset, metric, value, direction) patterns.
    """
    claims: List[Claim] = []
    if not text:
        return claims

    # Break into sentences
    sentences = re.split(r"(?<=[.!?])\s+", text)

    for idx, sentence in enumerate(sentences):
        sentence_clean = sentence.strip()
        if len(sentence_clean) < 25 or len(sentence_clean) > 500:
            continue

        direction: DirectionType = "no_effect"
        s_lower = sentence_clean.lower()

        if any(term in s_lower for term in IMPROVE_TERMS):
            direction = "improves"
        elif any(term in s_lower for term in DEGRADE_TERMS):
            direction = "degrades"

        # Detect dataset
        detected_dataset: Optional[str] = None
        for ds in KNOWN_DATASETS:
            if re.search(r"\b" + re.escape(ds) + r"\b", sentence_clean, re.IGNORECASE):
                detected_dataset = ds
                break

        # Detect metric
        detected_metric: Optional[str] = None
        for m in KNOWN_METRICS:
            if re.search(r"\b" + re.escape(m) + r"\b", sentence_clean, re.IGNORECASE):
                detected_metric = m
                break

        # Detect numerical value with precedence for percentages and score indicators
        val_match = re.search(r"([+\-]?\b\d{1,3}(?:\.\d+)?)\s*%", sentence_clean)
        if not val_match:
            val_match = re.search(r"(?:achieves|reaches|to|yields|scores|points)\s+([+\-]?\d{1,3}(?:\.\d+)?)", sentence_clean, re.IGNORECASE)
        if not val_match:
            val_match = re.search(r"(?<![\w\-])([+\-]?\d{1,3}\.\d+)(?![\w\-])", sentence_clean)

        val: Optional[float] = None
        if val_match:
            raw_v = val_match.group(1).replace("%", "").replace("+", "").strip()
            try:
                val = float(raw_v)
            except ValueError:
                val = None

        # Detect method candidate if direction or dataset/metric is observed
        if direction != "no_effect" or detected_dataset or detected_metric or val:
            # Extract method heuristic (look for capitalized words or known patterns)
            method_match = re.search(
                r"\b([A-Z][a-zA-Z0-9_\-]+(?:\s+[A-Z][a-zA-Z0-9_\-]+)?)\s+(?:achieves|improves|outperforms|models|demonstrates|yields|reaches)",
                sentence_clean
            )
            detected_method = method_match.group(1) if method_match else "Proposed Method"

            # Normalize task
            task_guess = "Language Modeling"
            if detected_dataset in ["GSM8K", "MATH"]:
                task_guess = "Mathematical Reasoning"
            elif detected_dataset in ["HumanEval", "MBPP"]:
                task_guess = "Code Generation"
            elif detected_dataset in ["MS-MARCO", "BEIR", "NQ"]:
                task_guess = "Information Retrieval"
            elif detected_dataset in ["MMLU", "ARC", "HellaSwag"]:
                task_guess = "General Knowledge Reasoning"

            claim_id = f"claim_{paper_id.replace(':', '_')}_{idx:02d}"
            claim = Claim(
                id=claim_id,
                text=sentence_clean,
                paper_id=paper_id,
                evidence_snippet=sentence_clean,
                task=task_guess,
                method=detected_method,
                dataset=detected_dataset or "General Benchmark",
                metric=detected_metric or "Accuracy",
                value=val,
                direction=direction,
                conditions=None,
                origin=origin,
                confidence=0.88 if (detected_dataset and val) else 0.72
            )
            claims.append(claim)

    return claims


def extract_claims_from_paper(paper: Paper) -> List[Claim]:
    """Extract claims from paper title and abstract."""
    combined_text = f"{paper.title}. {paper.abstract or ''}"
    claims = extract_claims_heuristic(combined_text, paper_id=paper.id, origin="literature")
    
    # If no claims parsed by heuristics, extract a foundational claim from the title and abstract
    if not claims and paper.abstract:
        first_sentence = paper.abstract.split(".")[0]
        claims.append(
            Claim(
                id=f"claim_{paper.id.replace(':', '_')}_00",
                text=first_sentence,
                paper_id=paper.id,
                evidence_snippet=first_sentence,
                task=paper.topics[0] if paper.topics else "Empirical Evaluation",
                method=paper.title.split(":")[0] if ":" in paper.title else "Method",
                dataset="Literature Benchmark",
                metric="Performance",
                value=None,
                direction="improves",
                origin="literature",
                confidence=0.70
            )
        )
    return claims


def extract_claims_from_papers(papers: List[Paper]) -> List[Claim]:
    """Extract structured claims across all papers in the registry."""
    all_claims: List[Claim] = []
    for paper in papers:
        claims = extract_claims_from_paper(paper)
        all_claims.extend(claims)
    return all_claims
