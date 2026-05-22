from collections.abc import Iterable
from typing import Any

from ._vendor import add_local_packages

add_local_packages()

from sklearn.metrics import precision_recall_fscore_support


def _as_sets(values: Iterable[set[str]]) -> list[set[str]]:
    return [set(value) for value in values]


def binary_f1_from_factor_sets(y_true_sets: Iterable[set[str]], y_pred_sets: Iterable[set[str]]) -> tuple[float, float, float]:
    y_true = [bool(value) for value in y_true_sets]
    y_pred = [bool(value) for value in y_pred_sets]
    precision, recall, f1, _ = precision_recall_fscore_support(
        y_true, y_pred, average="binary", zero_division=0
    )
    return float(precision), float(recall), float(f1)


def mean_jaccard_positive_only(y_true_sets: Iterable[set[str]], y_pred_sets: Iterable[set[str]]) -> float:
    y_true = _as_sets(y_true_sets)
    y_pred = _as_sets(y_pred_sets)
    scores: list[float] = []
    for true, pred in zip(y_true, y_pred):
        if not true:
            continue
        union = true | pred
        scores.append(len(true & pred) / len(union) if union else 0.0)
    return float(sum(scores) / len(scores)) if scores else 0.0


def autonomous_score(y_true_sets: Iterable[set[str]], y_pred_sets: Iterable[set[str]], alpha: float = 0.7) -> float:
    _, _, binary_f1 = binary_f1_from_factor_sets(y_true_sets, y_pred_sets)
    jaccard = mean_jaccard_positive_only(y_true_sets, y_pred_sets)
    return alpha * binary_f1 + (1 - alpha) * jaccard


def factor_metric_row(name: str, y_true_sets: list[set[str]], y_pred_sets: list[set[str]], alpha: float = 0.7) -> dict[str, Any]:
    precision, recall, f1 = binary_f1_from_factor_sets(y_true_sets, y_pred_sets)
    true_pred_rows = [pred for true, pred in zip(y_true_sets, y_pred_sets) if true and pred]
    return {
        "model": name,
        "precision": precision,
        "recall": recall,
        "binary_f1": f1,
        "jaccard_positive_only": mean_jaccard_positive_only(y_true_sets, y_pred_sets),
        "autonomous_score": autonomous_score(y_true_sets, y_pred_sets, alpha=alpha),
        "predicted_true_rows": sum(bool(pred) for pred in y_pred_sets),
        "avg_predicted_factors_per_positive_row": (
            sum(len(pred) for pred in true_pred_rows) / len(true_pred_rows) if true_pred_rows else 0.0
        ),
    }
