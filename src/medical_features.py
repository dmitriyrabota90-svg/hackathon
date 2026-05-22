import re
from typing import Any

import pandas as pd


MEDICAL_FEATURE_COLUMNS = [
    "stage_1",
    "stage_2",
    "stage_3",
    "degree_light",
    "degree_medium",
    "degree_severe",
    "no_function_impairment",
    "function_impairment",
    "moderate_function_impairment",
    "severe_function_impairment",
    "compensation",
    "decompensation",
    "remission",
    "stable_remission",
    "fit",
    "fit_except",
    "not_fit",
    "contraindicated",
    "no_contraindications",
]


def _clean_text(value: Any) -> str:
    if value is None or pd.isna(value):
        return ""
    return str(value).lower().replace("ё", "е")


def extract_medical_features(text: Any) -> dict[str, int]:
    value = _clean_text(text)
    features = {
        "stage_1": bool(re.search(r"\b1\s*степен|перв\w*\s+степен", value)),
        "stage_2": bool(re.search(r"\b2\s*степен|втор\w*\s+степен", value)),
        "stage_3": bool(re.search(r"\b3\s*степен|треть\w*\s+степен", value)),
        "degree_light": bool(re.search(r"легк\w*\s+степен|слаб\w*\s+степен", value)),
        "degree_medium": bool(re.search(r"средн\w*\s+степен", value)),
        "degree_severe": bool(re.search(r"тяжел\w*\s+степен|выраженн\w*\s+степен", value)),
        "no_function_impairment": bool(re.search(r"без\s+нарушени\w*\s+функци", value)),
        "function_impairment": bool(re.search(r"нарушени\w*\s+функци|с\s+нарушением\s+функци", value)),
        "moderate_function_impairment": bool(re.search(r"умеренн\w*\s+нарушени\w*\s+функци", value)),
        "severe_function_impairment": bool(re.search(r"выраженн\w*\s+нарушени\w*\s+функци|значительн\w*\s+нарушени\w*\s+функци", value)),
        "compensation": bool(re.search(r"компенсац|компенсирован", value)),
        "decompensation": bool(re.search(r"декомпенсац|декомпенсирован", value)),
        "remission": "ремисси" in value,
        "stable_remission": bool(re.search(r"стойк\w*\s+ремисси", value)),
        "fit": bool(re.search(r"\bгоден\b", value)),
        "fit_except": bool(re.search(r"годен\s+вне|\bвне\s+п\.?", value)),
        "not_fit": bool(re.search(r"не\s+годен", value)),
        "contraindicated": bool(re.search(r"противопоказан|противопоказания\s+выявлены", value)),
        "no_contraindications": bool(re.search(r"противопоказани\w*\s+не\s+выявлен|без\s+противопоказан", value)),
    }
    return {key: int(val) for key, val in features.items()}


def medical_feature_markers(text: Any) -> str:
    features = extract_medical_features(text)
    return " ".join(name for name, value in features.items() if value)


def extract_degree_label(text: Any) -> str:
    features = extract_medical_features(text)
    labels = []
    for name in ["degree_light", "degree_medium", "degree_severe"]:
        if features[name]:
            labels.append(name)
    return ", ".join(labels) if labels else "unknown"


def extract_stage_label(text: Any) -> str:
    features = extract_medical_features(text)
    labels = []
    for name in ["stage_1", "stage_2", "stage_3"]:
        if features[name]:
            labels.append(name)
    return ", ".join(labels) if labels else "unknown"
