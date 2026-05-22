from collections.abc import Iterable
from typing import Any

from ._vendor import add_local_packages

add_local_packages()

from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    precision_recall_fscore_support,
    roc_auc_score,
)


def _as_bool_list(values: Iterable[bool]) -> list[bool]:
    return [bool(value) for value in values]


def binary_metric_row(
    name: str,
    y_true: Iterable[bool],
    y_pred: Iterable[bool],
    y_score: Iterable[float] | None = None,
) -> dict[str, Any]:
    true = _as_bool_list(y_true)
    pred = _as_bool_list(y_pred)
    precision, recall, f1, _ = precision_recall_fscore_support(
        true, pred, average="binary", zero_division=0
    )
    row: dict[str, Any] = {
        "model": name,
        "accuracy": float(accuracy_score(true, pred)),
        "precision": float(precision),
        "recall": float(recall),
        "binary_f1": float(f1),
        "roc_auc": None,
    }
    if y_score is not None and len(set(true)) == 2:
        row["roc_auc"] = float(roc_auc_score(true, list(y_score)))
    return row


def binary_confusion(y_true: Iterable[bool], y_pred: Iterable[bool]) -> dict[str, int]:
    tn, fp, fn, tp = confusion_matrix(_as_bool_list(y_true), _as_bool_list(y_pred), labels=[False, True]).ravel()
    return {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)}
