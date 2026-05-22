from typing import Any

import pandas as pd

from .factor_features import add_factor_features, base_medical_text
from .parsing import parse_assigned_factors, parse_target_factors


PAIRWISE_COLUMNS = [
    "exam_row_id",
    "candidate_factor",
    "assigned_harmful_factors",
    "profpathologist_conclusion",
    "health_group",
    "mkb_code",
    "mkb_description",
    "specialist_conclusions",
    "combined_text",
]


def _row_value(row: pd.Series | dict[str, Any], column: str) -> Any:
    return row.get(column, "")


def make_factor_dataset(df: pd.DataFrame, is_train: bool = True) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for _, row in df.iterrows():
        assigned = parse_assigned_factors(row)
        target = parse_target_factors(row) if is_train else set()
        for candidate in sorted(assigned):
            item = {
                "exam_row_id": _row_value(row, "exam_row_id"),
                "candidate_factor": candidate,
                "assigned_harmful_factors": _row_value(row, "assigned_harmful_factors"),
                "profpathologist_conclusion": _row_value(row, "profpathologist_conclusion"),
                "health_group": _row_value(row, "health_group"),
                "mkb_code": _row_value(row, "mkb_code"),
                "mkb_description": _row_value(row, "mkb_description"),
                "specialist_conclusions": _row_value(row, "specialist_conclusions"),
                "combined_text": base_medical_text(row),
            }
            if is_train:
                item["target"] = int(candidate in target)
            rows.append(item)
    pairwise = pd.DataFrame(rows)
    if pairwise.empty:
        columns = PAIRWISE_COLUMNS + (["target"] if is_train else [])
        return pd.DataFrame(columns=columns)
    return add_factor_features(pairwise)
