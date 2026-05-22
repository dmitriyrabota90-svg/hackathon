import json
from pathlib import Path
from typing import Any

import pandas as pd

from . import config
from .parsing import parse_factors


REQUIRED_COLUMNS = [
    "exam_row_id",
    "profpathologist_conclusion",
    "health_group",
    "mkb_code",
    "mkb_description",
    "assigned_harmful_factors",
    "specialist_conclusions",
]


def _empty_mask(series: pd.Series) -> pd.Series:
    return series.isna() | (series.astype(str).str.strip() == "")


def _missing_share(df: pd.DataFrame) -> dict[str, float | None]:
    shares: dict[str, float | None] = {}
    for column in REQUIRED_COLUMNS:
        if column not in df.columns:
            shares[column] = None
        elif len(df) == 0:
            shares[column] = 0.0
        else:
            shares[column] = float(_empty_mask(df[column]).mean())
    return shares


def _assigned_factor_stats(df: pd.DataFrame) -> dict[str, Any]:
    if "assigned_harmful_factors" not in df.columns:
        return {"checked": False, "invalid_rows": None, "empty_rows": None, "avg_factors_per_non_empty_row": None}

    invalid_rows = 0
    empty_rows = 0
    counts: list[int] = []
    for value in df["assigned_harmful_factors"]:
        try:
            factors = parse_factors(value)
        except Exception:
            invalid_rows += 1
            factors = set()
        if not factors:
            empty_rows += 1
        else:
            counts.append(len(factors))
    return {
        "checked": True,
        "invalid_rows": invalid_rows,
        "empty_rows": empty_rows,
        "avg_factors_per_non_empty_row": sum(counts) / len(counts) if counts else 0.0,
    }


def _specialist_json_stats(df: pd.DataFrame) -> dict[str, Any]:
    if "specialist_conclusions" not in df.columns:
        return {"checked": False, "invalid_json_rows": None, "valid_json_rows": None, "empty_rows": None}

    invalid_json_rows = 0
    valid_json_rows = 0
    empty_rows = 0
    for value in df["specialist_conclusions"]:
        if pd.isna(value) or str(value).strip() == "":
            empty_rows += 1
            continue
        try:
            parsed = json.loads(str(value))
        except json.JSONDecodeError:
            invalid_json_rows += 1
            continue
        if isinstance(parsed, list):
            valid_json_rows += 1
        else:
            invalid_json_rows += 1
    return {
        "checked": True,
        "invalid_json_rows": invalid_json_rows,
        "valid_json_rows": valid_json_rows,
        "empty_rows": empty_rows,
    }


def _validate_common(df: pd.DataFrame, mode: str) -> dict[str, Any]:
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    duplicate_exam_row_id = None
    exam_row_id_present = "exam_row_id" in df.columns
    if exam_row_id_present:
        duplicate_exam_row_id = int(df["exam_row_id"].duplicated().sum())

    warnings: list[str] = []
    if missing_columns:
        warnings.append(f"Missing columns: {', '.join(missing_columns)}")
    if duplicate_exam_row_id:
        warnings.append(f"Duplicate exam_row_id rows: {duplicate_exam_row_id}")

    return {
        "mode": mode,
        "row_count": int(len(df)),
        "columns": list(df.columns),
        "required_columns": REQUIRED_COLUMNS,
        "missing_columns": missing_columns,
        "exam_row_id_present": exam_row_id_present,
        "duplicate_exam_row_id": duplicate_exam_row_id,
        "missing_share": _missing_share(df),
        "assigned_harmful_factors": _assigned_factor_stats(df),
        "specialist_conclusions_json": _specialist_json_stats(df),
        "warnings": warnings,
        "valid": not missing_columns and duplicate_exam_row_id == 0,
    }


def validate_binary_input(df: pd.DataFrame) -> dict[str, Any]:
    return _validate_common(df, mode="binary")


def validate_battle_input(df: pd.DataFrame) -> dict[str, Any]:
    return _validate_common(df, mode="battle")


def write_validation_report(result: dict[str, Any], path: str | Path = config.REPORTS_DIR / "final" / "data_validation_report.md") -> None:
    report_path = Path(path)
    report_path.parent.mkdir(parents=True, exist_ok=True)

    missing_rows = []
    for column, share in result["missing_share"].items():
        value = "column missing" if share is None else f"{share:.2%}"
        missing_rows.append(f"| `{column}` | {value} |")

    lines = [
        "# Data Validation Report",
        "",
        f"- mode: `{result['mode']}`",
        f"- row_count: `{result['row_count']}`",
        f"- valid: `{result['valid']}`",
        f"- exam_row_id_present: `{result['exam_row_id_present']}`",
        f"- duplicate_exam_row_id: `{result['duplicate_exam_row_id']}`",
        "",
        "## Missing Columns",
        "",
        ", ".join(f"`{column}`" for column in result["missing_columns"]) if result["missing_columns"] else "No missing required columns.",
        "",
        "## Missing Share",
        "",
        "| Column | Missing share |",
        "|---|---:|",
        *missing_rows,
        "",
        "## assigned_harmful_factors",
        "",
        f"```json\n{json.dumps(result['assigned_harmful_factors'], ensure_ascii=False, indent=2)}\n```",
        "",
        "## specialist_conclusions JSON",
        "",
        f"```json\n{json.dumps(result['specialist_conclusions_json'], ensure_ascii=False, indent=2)}\n```",
        "",
        "## Warnings",
        "",
        "\n".join(f"- {warning}" for warning in result["warnings"]) if result["warnings"] else "No warnings.",
        "",
    ]
    report_path.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    from .data import load_test

    validation = validate_battle_input(load_test())
    write_validation_report(validation)
    print(json.dumps(validation, ensure_ascii=False, indent=2))
