import json
import math
import re
from typing import Any

import pandas as pd


def _is_empty(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, float) and math.isnan(value):
        return True
    if pd.isna(value):
        return True
    return str(value).strip() == ""


def normalize_factor_code(code: Any) -> str:
    if _is_empty(code):
        return ""
    text = str(code).strip()
    text = re.sub(r"\s+", "", text)
    text = text.replace(",", ".")
    return text


def _factor_sort_key(code: str) -> tuple:
    parts = re.split(r"(\d+)", code)
    key: list[Any] = []
    for part in parts:
        key.append(int(part) if part.isdigit() else part)
    return tuple(key)


def parse_factors(value: Any) -> set[str]:
    if _is_empty(value):
        return set()
    factors = set()
    for raw_code in str(value).split(";"):
        code = normalize_factor_code(raw_code)
        if code:
            factors.add(code)
    return factors


def make_binary_target(value: Any) -> bool:
    return bool(parse_factors(value))


def format_factors(factors: set[str] | list[str] | tuple[str, ...]) -> str:
    clean = {normalize_factor_code(code) for code in factors if normalize_factor_code(code)}
    return "; ".join(sorted(clean, key=_factor_sort_key))


def parse_assigned_factors(row: pd.Series | dict[str, Any]) -> set[str]:
    return parse_factors(row.get("assigned_harmful_factors", ""))


def parse_target_factors(row: pd.Series | dict[str, Any]) -> set[str]:
    assigned = parse_assigned_factors(row)
    target = parse_factors(row.get("contraindicated_factors", ""))
    return target & assigned


def parse_specialist_conclusions(json_text: Any) -> list[dict[str, str]]:
    if _is_empty(json_text):
        return []
    try:
        parsed = json.loads(str(json_text))
    except (TypeError, json.JSONDecodeError):
        return []
    if not isinstance(parsed, list):
        return []

    items: list[dict[str, str]] = []
    keys = ["specialist", "conclusion", "health_group", "mkb_code", "mkb_description"]
    for item in parsed:
        if not isinstance(item, dict):
            continue
        cleaned = {}
        for key in keys:
            value = item.get(key, "")
            cleaned[key] = "" if _is_empty(value) else str(value).strip()
        items.append(cleaned)
    return items


def self_check() -> None:
    assert parse_factors(None) == set()
    assert parse_factors(float("nan")) == set()
    assert parse_factors(" 6.1 ; 17; ") == {"6.1", "17"}
    assert make_binary_target("") is False
    assert make_binary_target(float("nan")) is False
    assert make_binary_target("6.1") is True
    assert make_binary_target("6.1;17") is True
    assert format_factors({"17", "6.1"}) == "6.1; 17"
    row = {"assigned_harmful_factors": "6.1; 17", "contraindicated_factors": "6.1; 99"}
    assert parse_target_factors(row) == {"6.1"}
    assert parse_specialist_conclusions("{bad json") == []


if __name__ == "__main__":
    self_check()
    print("parsing self_check OK")
