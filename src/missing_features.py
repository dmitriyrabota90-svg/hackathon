from typing import Any

import pandas as pd


MISSING_SOURCE_COLUMNS = [
    "profpathologist_conclusion",
    "health_group",
    "mkb_code",
    "mkb_description",
    "assigned_harmful_factors",
    "specialist_conclusions",
]

MISSING_INDICATOR_COLUMNS = [f"missing_{column}" for column in MISSING_SOURCE_COLUMNS]
MISSING_NUMERIC_COLUMNS = MISSING_INDICATOR_COLUMNS + ["missing_any_main_field", "missing_count"]
MISSING_CATEGORICAL_COLUMNS = ["missing_pattern"]


def is_missing_value(value: Any) -> bool:
    if value is None:
        return True
    try:
        if pd.isna(value):
            return True
    except (TypeError, ValueError):
        pass
    return str(value).strip() == ""


def _pattern(row: pd.Series) -> str:
    missing = [column for column in MISSING_SOURCE_COLUMNS if bool(row[f"missing_{column}"])]
    return "|".join(missing) if missing else "none"


def add_missing_features(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    for column in MISSING_SOURCE_COLUMNS:
        indicator = f"missing_{column}"
        if column not in result.columns:
            result[indicator] = 1
        else:
            result[indicator] = result[column].map(is_missing_value).astype(int)
    result["missing_count"] = result[MISSING_INDICATOR_COLUMNS].sum(axis=1).astype(int)
    result["missing_any_main_field"] = (result["missing_count"] > 0).astype(int)
    result["missing_pattern"] = result.apply(_pattern, axis=1)
    return result
