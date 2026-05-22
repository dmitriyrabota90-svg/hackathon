from typing import Any

import pandas as pd

from .parsing import format_factors, parse_assigned_factors, parse_specialist_conclusions


TEXT_COLUMNS = [
    "profpathologist_conclusion",
    "health_group",
    "mkb_code",
    "mkb_description",
    "assigned_harmful_factors",
]


def _clean(value: Any) -> str:
    if pd.isna(value):
        return ""
    return str(value).strip()


def build_combined_text(row: pd.Series | dict[str, Any]) -> str:
    parts: list[str] = []
    for column in TEXT_COLUMNS:
        value = _clean(row.get(column, ""))
        if value:
            parts.append(value)

    assigned = format_factors(parse_assigned_factors(row))
    if assigned:
        parts.append(assigned)

    for item in parse_specialist_conclusions(row.get("specialist_conclusions", "")):
        for key in ["specialist", "conclusion", "health_group", "mkb_code", "mkb_description"]:
            value = item.get(key, "").strip()
            if value:
                parts.append(value)
    return " | ".join(parts)


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    result["combined_text"] = result.apply(build_combined_text, axis=1)
    result["assigned_set"] = result.apply(parse_assigned_factors, axis=1)
    return result
