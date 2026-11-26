"""Contradiction Detection Evaluation Benchmark.

Calculates Precision, Recall, F1, and Accuracy against hand-labeled
ground truth claim pairs for pitch quoting.
"""

import json
import sys
from pathlib import Path

# Ensure root directory is on PYTHONPATH
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from typing import Dict, Any

from backend.models.claim import Claim
from tools.contradiction_engine import find_contradictions


def run_contradiction_evaluation(
    benchmark_path: str = "eval/claims_ground_truth.json"
) -> Dict[str, Any]:
    """Run evaluation benchmark across hand-labeled empirical claim pairs."""
    with open(benchmark_path, "r", encoding="utf-8") as f:
        pairs = json.load(f)

    tp = 0
    fp = 0
    fn = 0
    tn = 0

    results = []

    for item in pairs:
        pair_id = item["pair_id"]
        raw_a = dict(item["claim_a"])
        raw_a.setdefault("text", f"Evaluation on {raw_a.get('dataset')} indicates {raw_a.get('direction')}.")
        raw_b = dict(item["claim_b"])
        raw_b.setdefault("text", f"Evaluation on {raw_b.get('dataset')} indicates {raw_b.get('direction')}.")
        c_a = Claim(**raw_a)
        c_b = Claim(**raw_b)
        ground_truth = item["is_contradiction"]

        # Run contradiction engine on this pair
        detected = find_contradictions([c_a, c_b])
        predicted = len(detected) > 0

        if predicted and ground_truth:
            tp += 1
            verdict = "TP"
        elif predicted and not ground_truth:
            fp += 1
            verdict = "FP"
        elif not predicted and ground_truth:
            fn += 1
            verdict = "FN"
        else:
            tn += 1
            verdict = "TN"

        results.append({
            "pair_id": pair_id,
            "ground_truth": ground_truth,
            "predicted": predicted,
            "verdict": verdict,
            "rationale": detected[0].rationale if detected else "No conflict detected"
        })

    total = len(pairs)
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
    accuracy = (tp + tn) / total if total > 0 else 0.0

    metrics = {
        "total_pairs": total,
        "true_positives": tp,
        "false_positives": fp,
        "false_negatives": fn,
        "true_negatives": tn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1_score": round(f1, 4),
        "accuracy": round(accuracy, 4),
        "detailed_results": results
    }

    return metrics


if __name__ == "__main__":
    metrics = run_contradiction_evaluation()
    print("=" * 60)
    print("      CONTRADICTION ENGINE EMPIRICAL BENCHMARK       ")
    print("=" * 60)
    print(f"Total Evaluated Claim Pairs: {metrics['total_pairs']}")
    print(f"True Positives (TP):         {metrics['true_positives']}")
    print(f"False Positives (FP):        {metrics['false_positives']}")
    print(f"False Negatives (FN):        {metrics['false_negatives']}")
    print(f"True Negatives (TN):         {metrics['true_negatives']}")
    print("-" * 60)
    print(f"Precision:                   {metrics['precision'] * 100:.1f}%")
    print(f"Recall:                      {metrics['recall'] * 100:.1f}%")
    print(f"F1 Score:                    {metrics['f1_score'] * 100:.1f}%")
    print(f"Overall Accuracy:            {metrics['accuracy'] * 100:.1f}%")
    print("=" * 60)
