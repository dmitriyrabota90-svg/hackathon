import re

import pandas as pd

from .factor_features import base_medical_text
from .parsing import parse_assigned_factors

CODE_PATTERN = r"\d+(?:\.\d+)*"

RULE_PATTERNS = [
    re.compile(rf"\bгоден\s+вне\s+п\.?\s*({CODE_PATTERN})", re.IGNORECASE),
    re.compile(rf"\bгоден\s+вне\s+п\.п\.?\s*([0-9.,;\s]+)", re.IGNORECASE),
    re.compile(rf"\bвне\s+п\.?\s*({CODE_PATTERN})", re.IGNORECASE),
    re.compile(rf"\bвне\s+п\.п\.?\s*([0-9.,;\s]+)", re.IGNORECASE),
    re.compile(rf"\bне\s+годен\s+по\s+п\.?\s*({CODE_PATTERN})", re.IGNORECASE),
    re.compile(rf"\bпротивопоказан\w*\s+п\.?\s*([0-9.,;\s]+)", re.IGNORECASE),
    re.compile(rf"\bпротивопоказания\s+по\s+п\.?\s*({CODE_PATTERN})", re.IGNORECASE),
]


def _extract_codes(text: str) -> set[str]:
    return {code.replace(",", ".") for code in re.findall(CODE_PATTERN, text)}


def extract_rule_codes(text: str) -> set[str]:
    found: set[str] = set()
    for pattern in RULE_PATTERNS:
        for match in pattern.finditer(text or ""):
            found.update(_extract_codes(match.group(0)))
    return found


def extract_rule_factors(row: pd.Series | dict) -> set[str]:
    assigned = parse_assigned_factors(row)
    text = base_medical_text(row)
    return extract_rule_codes(text) & assigned


def extract_rule_factor_map(df: pd.DataFrame) -> dict[int, set[str]]:
    return {int(row["exam_row_id"]): extract_rule_factors(row) for _, row in df.iterrows()}
