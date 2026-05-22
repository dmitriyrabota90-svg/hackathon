import re
from collections import Counter
from typing import Any

import pandas as pd

from .features import add_features
from .medical_features import MEDICAL_FEATURE_COLUMNS, extract_medical_features
from .parsing import parse_specialist_conclusions


TEXT_AUDIT_COLUMNS = [
    "profpathologist_conclusion",
    "specialist_conclusions",
    "mkb_description",
    "combined_text",
]

MEDICAL_PREPROCESSING_FEATURE_COLUMNS = [
    "has_degree",
    "degree_value",
    "has_remission",
    "has_compensation",
    "has_decompensation",
    "has_function_impairment",
    "has_no_function_impairment",
    "count_mkb",
    "count_diagnosis",
    "count_specialists",
    "len_text",
]

SAFE_MEDICAL_TOKENS = [
    "NO_CONTRA",
    "DEGREE_1",
    "DEGREE_2",
    "DEGREE_3",
    "AG_1",
    "AG_2",
    "AG_3",
    "REMISSION",
    "COMPENSATION",
    "DECOMPENSATION",
    "FUNCTION_IMPAIRMENT",
    "NO_FUNCTION_IMPAIRMENT",
]


def clean_text(value: Any) -> str:
    if value is None or pd.isna(value):
        return ""
    return re.sub(r"\s+", " ", str(value).strip())


def specialist_text(value: Any) -> str:
    parts: list[str] = []
    for item in parse_specialist_conclusions(value):
        for key in ["specialist", "conclusion", "health_group", "mkb_code", "mkb_description"]:
            text = item.get(key, "").strip()
            if text:
                parts.append(text)
    return " | ".join(parts)


def _roman_to_int(value: str) -> str:
    mapping = {"i": "1", "ii": "2", "iii": "3", "iv": "4", "v": "5"}
    return mapping.get(value.lower(), value)


def _degree_tokens(text: str) -> list[str]:
    value = text.lower()
    tokens: list[str] = []
    patterns = [
        (r"\b(?:1|i|перв(?:ой|ая)?)\s*(?:ст\.?|степ(?:ени|ень)?)", "DEGREE_1"),
        (r"\b(?:2|ii|втор(?:ой|ая)?)\s*(?:ст\.?|степ(?:ени|ень)?)", "DEGREE_2"),
        (r"\b(?:3|iii|треть(?:ей|я)?)\s*(?:ст\.?|степ(?:ени|ень)?)", "DEGREE_3"),
        (r"слаб\w*\s+степ", "DEGREE_1"),
        (r"средн\w*\s+степ", "DEGREE_2"),
        (r"тяжел\w*\s+степ|выраженн\w*\s+степ", "DEGREE_3"),
    ]
    for pattern, token in patterns:
        if re.search(pattern, value):
            tokens.append(token)
    return sorted(set(tokens))


def _hypertension_tokens(text: str) -> list[str]:
    value = text.lower()
    tokens: list[str] = []
    if not re.search(r"\b(аг|гб|гипертенз|гипертоническ)", value):
        return tokens
    stage_patterns = [
        (r"(?:аг|гб|гипертенз\w*|гипертоническ\w*(?:\s+болезн\w*)?).{0,20}\b(?:1|i)\s*(?:ст\.?|стад|степ)", "AG_1"),
        (r"(?:аг|гб|гипертенз\w*|гипертоническ\w*(?:\s+болезн\w*)?).{0,20}\b(?:2|ii)\s*(?:ст\.?|стад|степ)", "AG_2"),
        (r"(?:аг|гб|гипертенз\w*|гипертоническ\w*(?:\s+болезн\w*)?).{0,20}\b(?:3|iii)\s*(?:ст\.?|стад|степ)", "AG_3"),
        (r"(?:перв(?:ой|ая)|1)\s+степени.{0,30}(?:аг|гипертенз)", "AG_1"),
        (r"(?:втор(?:ой|ая)|2)\s+степени.{0,30}(?:аг|гипертенз)", "AG_2"),
        (r"(?:треть(?:ей|я)|3)\s+степени.{0,30}(?:аг|гипертенз)", "AG_3"),
    ]
    for pattern, token in stage_patterns:
        if re.search(pattern, value):
            tokens.append(token)
    if not tokens:
        tokens.append("AG")
    return sorted(set(tokens))


def _state_tokens(text: str) -> list[str]:
    value = text.lower()
    token_patterns = [
        (r"противопоказани\w*\s+не\s+выявл|без\s+противопоказан", "NO_CONTRA"),
        (r"не\s+обнаружен|не\s+выявлен|патологи\w*\s+не\s+выявлен", "NOT_FOUND"),
        (r"\bремисси", "REMISSION"),
        (r"стойк\w*\s+ремисси", "STABLE_REMISSION"),
        (r"компенсац|компенсирован", "COMPENSATION"),
        (r"декомпенсац|декомпенсирован", "DECOMPENSATION"),
        (r"без\s+нарушени\w*\s+функци", "NO_FUNCTION_IMPAIRMENT"),
        (r"нарушени\w*\s+функци|с\s+нарушением\s+функци", "FUNCTION_IMPAIRMENT"),
        (r"не\s+годен", "NOT_FIT"),
        (r"годен\s+вне|\bвне\s+п\.?", "FIT_EXCEPT"),
        (r"противопоказан|противопоказания\s+выявлены", "CONTRA_TEXT"),
    ]
    tokens = [token for pattern, token in token_patterns if re.search(pattern, value)]
    return sorted(set(tokens))


def normalization_tokens(text: Any) -> list[str]:
    value = clean_text(text)
    if not value:
        return []
    tokens = []
    tokens.extend(_degree_tokens(value))
    tokens.extend(_hypertension_tokens(value))
    tokens.extend(_state_tokens(value))
    return sorted(set(tokens))


def safe_medical_tokens(text: Any) -> list[str]:
    tokens = set(normalization_tokens(text))
    return [token for token in SAFE_MEDICAL_TOKENS if token in tokens]


def append_safe_medical_tokens(text: Any) -> str:
    value = clean_text(text)
    tokens = safe_medical_tokens(value)
    if not tokens:
        return value
    return f"{value} {' '.join(tokens)}".strip()


def normalize_medical_text(text: Any) -> str:
    value = clean_text(text)
    tokens = normalization_tokens(value)
    if not value:
        return " ".join(tokens)
    if not tokens:
        return value
    return value + " | " + " ".join(tokens)


def count_specialists(value: Any) -> int:
    return sum(1 for item in parse_specialist_conclusions(value) if item.get("specialist", "").strip())


def extract_medical_preprocessing_features(row: pd.Series | dict[str, Any]) -> dict[str, int]:
    text = clean_text(row.get("combined_text", ""))
    value = text.lower()
    degree_tokens = _degree_tokens(value)
    degree_values = [int(token.rsplit("_", 1)[1]) for token in degree_tokens if token.startswith("DEGREE_")]
    return {
        "has_degree": int(bool(degree_values)),
        "degree_value": max(degree_values) if degree_values else 0,
        "has_remission": int(bool(re.search(r"\bремисси", value))),
        "has_compensation": int(bool(re.search(r"компенсац|компенсирован", value))),
        "has_decompensation": int(bool(re.search(r"декомпенсац|декомпенсирован", value))),
        "has_function_impairment": int(bool(re.search(r"нарушени\w*\s+функци|с\s+нарушением\s+функци", value))),
        "has_no_function_impairment": int(bool(re.search(r"без\s+нарушени\w*\s+функци", value))),
        "count_mkb": len(re.findall(r"\b[A-ZА-Я]\d{2}(?:\.\d+)?\b", text, flags=re.IGNORECASE)),
        "count_diagnosis": len(re.findall(r"\b(?:диагноз|болезн|гипертенз|миоп|астигмат|ожир|грыж|анеми|стенокард|дерматит)\w*", value)),
        "count_specialists": count_specialists(row.get("specialist_conclusions", "")),
        "len_text": len(text),
    }


def add_medical_text_preprocessing(df: pd.DataFrame) -> pd.DataFrame:
    result = add_features(df)
    medical_rows = [extract_medical_features(text) for text in result["combined_text"]]
    medical = pd.DataFrame(medical_rows, index=result.index)
    for column in MEDICAL_FEATURE_COLUMNS:
        result[column] = medical[column].astype(int) if column in medical.columns else 0
    result["combined_text"] = result["combined_text"].apply(normalize_medical_text)
    rows = [extract_medical_preprocessing_features(row) for _, row in result.iterrows()]
    features = pd.DataFrame(rows, index=result.index)
    for column in MEDICAL_PREPROCESSING_FEATURE_COLUMNS:
        result[column] = features[column].astype(int)
    return result


def token_counter(df: pd.DataFrame, column: str) -> pd.DataFrame:
    counter: Counter[str] = Counter()
    for value in df[column].fillna(""):
        counter.update(normalization_tokens(value))
    return pd.DataFrame(counter.most_common(30), columns=["token", "count"])
