import re
from typing import Any

import pandas as pd

from .medical_features import MEDICAL_FEATURE_COLUMNS, extract_medical_features, medical_feature_markers
from .parsing import format_factors, parse_assigned_factors, parse_specialist_conclusions


def _clean(value: Any) -> str:
    if value is None or pd.isna(value):
        return ""
    return str(value).strip()


def specialist_text(json_text: Any) -> str:
    parts: list[str] = []
    for item in parse_specialist_conclusions(json_text):
        for key in ["specialist", "conclusion", "health_group", "mkb_code", "mkb_description"]:
            value = item.get(key, "").strip()
            if value:
                parts.append(value)
    return " | ".join(parts)


def base_medical_text(row: pd.Series | dict[str, Any]) -> str:
    parts = [
        _clean(row.get("profpathologist_conclusion", "")),
        _clean(row.get("health_group", "")),
        _clean(row.get("mkb_code", "")),
        _clean(row.get("mkb_description", "")),
        format_factors(parse_assigned_factors(row)),
        specialist_text(row.get("specialist_conclusions", "")),
    ]
    return " | ".join(part for part in parts if part)


def _contains_factor(text: str, factor: str) -> bool:
    if not factor:
        return False
    return re.search(rf"(?<!\d){re.escape(factor)}(?!\d)", text, flags=re.IGNORECASE) is not None


def _near_factor(text: str, factor: str, words_pattern: str, window: int = 80) -> bool:
    if not factor:
        return False
    factor_pattern = re.escape(factor)
    pattern_left = rf"({words_pattern}).{{0,{window}}}(?<!\d){factor_pattern}(?!\d)"
    pattern_right = rf"(?<!\d){factor_pattern}(?!\d).{{0,{window}}}({words_pattern})"
    return bool(
        re.search(pattern_left, text, flags=re.IGNORECASE | re.DOTALL)
        or re.search(pattern_right, text, flags=re.IGNORECASE | re.DOTALL)
    )


def factor_flags(row: pd.Series | dict[str, Any]) -> dict[str, int]:
    factor = _clean(row.get("candidate_factor", ""))
    prof_text = _clean(row.get("profpathologist_conclusion", ""))
    full_text = base_medical_text(row)
    near_words = r"вне|не\s+годен|противопоказан\w*|противопоказания|ограничени\w*|п\.|пункт"
    flags = extract_medical_features(full_text)
    flags.update(
        {
            "candidate_factor_in_prof_text": int(_contains_factor(prof_text, factor)),
            "candidate_factor_near_signal": int(_near_factor(prof_text, factor, near_words)),
        }
    )
    return flags


def build_combined_text_factor(row: pd.Series | dict[str, Any]) -> str:
    factor = _clean(row.get("candidate_factor", ""))
    text = base_medical_text(row)
    markers = medical_feature_markers(text)
    if factor_flags(row).get("candidate_factor_near_signal", 0):
        markers = f"{markers} candidate_factor_near_signal".strip()
    if factor_flags(row).get("candidate_factor_in_prof_text", 0):
        markers = f"{markers} candidate_factor_in_prof_text".strip()
    parts = [
        factor,
        f"фактор {factor}" if factor else "",
        _clean(row.get("assigned_harmful_factors", "")),
        text,
        markers,
    ]
    return " | ".join(part for part in parts if part)


def add_factor_features(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    flags = result.apply(factor_flags, axis=1, result_type="expand")
    manual_columns = MEDICAL_FEATURE_COLUMNS + ["candidate_factor_in_prof_text", "candidate_factor_near_signal"]
    for column in manual_columns:
        result[column] = flags[column].astype(int) if column in flags.columns else 0
    result["combined_text_factor"] = result.apply(build_combined_text_factor, axis=1)
    return result
