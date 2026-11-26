"""Method x Task Matrix and Research Gap Discovery Tool."""

import logging
from typing import List, Dict, Any, Tuple
from collections import defaultdict

from backend.models.claim import Claim
from backend.models.findings import Gap
from backend.models.paper import Paper

logger = logging.getLogger("GapMatrix")


def build_method_task_matrix(claims: List[Claim], papers: List[Paper]) -> Dict[str, Any]:
    """
    Construct a dense 2D Method x Task matrix from extracted claims and topics.
    Returns matrix data suitable for D3 / SVG heatmap visualization.
    """
    matrix_cells: Dict[Tuple[str, str], List[str]] = defaultdict(list)
    methods_set = set()
    tasks_set = set()

    for c in claims:
        m = c.method or "General Method"
        t = c.task or c.dataset or "General Task"
        methods_set.add(m)
        tasks_set.add(t)
        matrix_cells[(m, t)].append(c.paper_id)

    # If matrix is sparse from claims alone, enrich with paper topics
    if len(methods_set) < 3 or len(tasks_set) < 3:
        for p in papers:
            top_method = p.title.split(":")[0] if ":" in p.title else "Core Architecture"
            methods_set.add(top_method)
            for topic in p.topics[:3]:
                tasks_set.add(topic)
                matrix_cells[(top_method, topic)].append(p.id)

    methods = sorted(list(methods_set))[:8]
    tasks = sorted(list(tasks_set))[:8]

    grid: List[List[Dict[str, Any]]] = []
    for m in methods:
        row: List[Dict[str, Any]] = []
        for t in tasks:
            pids = list(dict.fromkeys(matrix_cells.get((m, t), [])))
            row.append({
                "method": m,
                "task": t,
                "count": len(pids),
                "paper_ids": pids
            })
        grid.append(row)

    return {
        "methods": methods,
        "tasks": tasks,
        "grid": grid
    }


def find_gaps(claims: List[Claim], papers: List[Paper], min_neighbor_density: int = 2) -> List[Gap]:
    """
    Discover high-value research gaps:
    An empty cell (method M, task T) whose row (method M on other tasks)
    and column (task T across other methods) are dense with evidence.
    """
    matrix_data = build_method_task_matrix(claims, papers)
    methods = matrix_data["methods"]
    tasks = matrix_data["tasks"]
    grid = matrix_data["grid"]

    # Precalculate row counts (how many tasks method M is applied to)
    row_counts: Dict[str, int] = defaultdict(int)
    row_papers: Dict[str, List[str]] = defaultdict(list)
    # Precalculate col counts (how many methods applied to task T)
    col_counts: Dict[str, int] = defaultdict(int)
    col_papers: Dict[str, List[str]] = defaultdict(list)

    for r_idx, m in enumerate(methods):
        for c_idx, t in enumerate(tasks):
            cell = grid[r_idx][c_idx]
            cnt = cell["count"]
            pids = cell["paper_ids"]
            if cnt > 0:
                row_counts[m] += 1
                row_papers[m].extend(pids)
                col_counts[t] += 1
                col_papers[t].extend(pids)

    gaps: List[Gap] = []

    for r_idx, m in enumerate(methods):
        for c_idx, t in enumerate(tasks):
            cell = grid[r_idx][c_idx]
            # Gap criteria: Cell is empty (0 evaluations), but row and column have evidence
            if cell["count"] == 0:
                r_density = row_counts[m]
                c_density = col_counts[t]
                total_neighbors = r_density + c_density

                if total_neighbors >= min_neighbor_density and r_density > 0 and c_density > 0:
                    # Supporting papers are the neighbor papers establishing the method and task viability
                    supporting_pids = list(dict.fromkeys(row_papers[m] + col_papers[t]))
                    
                    # Compute transparent gap score [0.0 - 1.0]
                    norm_score = min(1.0, (r_density * c_density) / (max(len(tasks) - 1, 1) * max(len(methods) - 1, 1)) * 2.5)
                    norm_score = round(max(0.40, norm_score), 2)

                    gap = Gap(
                        id=f"gap_{len(gaps) + 1:03d}",
                        method=m,
                        untested_target=t,
                        neighbor_evidence_count=total_neighbors,
                        supporting_paper_ids=supporting_pids[:10],
                        supporting_claim_ids=[],
                        gap_score=norm_score
                    )
                    gaps.append(gap)

    # Sort by gap score descending
    gaps.sort(key=lambda g: g.gap_score, reverse=True)
    logger.info(f"Discovered {len(gaps)} empirical research gaps.")
    return gaps[:10]
