"""Contradiction Detection Engine for Empirical Literature Claims."""

import logging
from typing import List, Dict, Tuple, Optional
from collections import defaultdict

from backend.models.claim import Claim
from backend.models.findings import Contradiction, ConflictType, NLILabel

logger = logging.getLogger("ContradictionEngine")


def normalize_token(token: Optional[str]) -> str:
    """Normalize string token for matching."""
    if not token:
        return ""
    return token.strip().lower()


def find_contradictions(
    claims: List[Claim],
    tolerance_magnitude: float = 8.0
) -> List[Contradiction]:
    """
    Detect empirical contradictions across claims:
    1. Group claims by shared (task, dataset, metric) or (dataset, metric).
    2. Flag directional conflicts (improves vs degrades).
    3. Flag magnitude discrepancies beyond tolerance.
    4. Construct grounded Contradiction findings.
    """
    contradictions: List[Contradiction] = []
    if len(claims) < 2:
        return contradictions

    # Group claims by shared evaluation target
    grouped: Dict[Tuple[str, str, str], List[Claim]] = defaultdict(list)
    for c in claims:
        key = (
            normalize_token(c.task),
            normalize_token(c.dataset),
            normalize_token(c.metric)
        )
        grouped[key].append(c)

    seen_pairs = set()

    for (task_norm, dataset_norm, metric_norm), group in grouped.items():
        if len(group) < 2:
            continue

        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                c1 = group[i]
                c2 = group[j]

                # Only compare claims from different papers to find cross-study contradictions
                if c1.paper_id == c2.paper_id:
                    continue

                pair_key = tuple(sorted([c1.id, c2.id]))
                if pair_key in seen_pairs:
                    continue

                conflict_type: Optional[ConflictType] = None
                rationale: str = ""

                # 1. Directional Conflict
                if (c1.direction == "improves" and c2.direction == "degrades") or \
                   (c1.direction == "degrades" and c2.direction == "improves"):
                    conflict_type = "direction"
                    c_imp = c1 if c1.direction == "improves" else c2
                    c_deg = c2 if c1.direction == "improves" else c1
                    rationale = (
                        f"Direct directional contradiction on {c1.dataset or 'benchmark'} ({c1.metric or 'metric'}): "
                        f"Paper {c_imp.paper_id} reports performance gains, whereas Paper {c_deg.paper_id} reports "
                        f"degradation under comparative conditions."
                    )

                # 2. Magnitude Discrepancy
                elif c1.value is not None and c2.value is not None:
                    diff = abs(c1.value - c2.value)
                    if diff >= tolerance_magnitude:
                        conflict_type = "magnitude"
                        rationale = (
                            f"Significant numerical divergence of {diff:.1f} points on {c1.dataset} ({c1.metric}): "
                            f"{c1.paper_id} reports {c1.value}, while {c2.paper_id} reports {c2.value}."
                        )

                if conflict_type:
                    seen_pairs.add(pair_key)
                    contra = Contradiction(
                        id=f"contra_{len(contradictions) + 1:03d}",
                        claim_a_id=c1.id,
                        claim_b_id=c2.id,
                        shared_task=c1.task or "Empirical Evaluation",
                        shared_dataset=c1.dataset or "Benchmark",
                        shared_metric=c1.metric or "Performance",
                        conflict_type=conflict_type,
                        nli_label="contradiction",
                        rationale=rationale,
                        supporting_paper_ids=list(dict.fromkeys([c1.paper_id, c2.paper_id])),
                        supporting_claim_ids=[c1.id, c2.id]
                    )
                    contradictions.append(contra)

    logger.info(f"Identified {len(contradictions)} empirical contradictions across literature.")
    return contradictions
