"""Avaliação do classificador por regras sobre o dataset sintético rotulado."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from .classifier import classify

DATASET_PATH = Path(__file__).resolve().parent.parent / "data" / "synthetic_cases.json"


def load_dataset(path: Path = DATASET_PATH) -> list[dict]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def evaluate(path: Path = DATASET_PATH) -> dict:
    dataset = load_dataset(path)
    errors = []
    per_category_total: Counter[str] = Counter()
    per_category_correct: Counter[str] = Counter()
    for item in dataset:
        result = classify(item["text"])
        per_category_total[item["category"]] += 1
        if result.category == item["category"]:
            per_category_correct[item["category"]] += 1
        else:
            errors.append(
                {"id": item["id"], "expected": item["category"],
                 "predicted": result.category, "confidence": result.confidence}
            )
    total = len(dataset)
    correct = total - len(errors)
    return {
        "dataset": "synthetic_cases.json (100% sintético)",
        "total": total,
        "correct": correct,
        "accuracy": round(correct / total, 4) if total else 0.0,
        "per_category": {
            cat: {"correct": per_category_correct[cat], "total": per_category_total[cat]}
            for cat in sorted(per_category_total)
        },
        "errors": errors,
        "note": "Acurácia sobre texto sintético rotulado; não é desempenho em produção.",
    }
