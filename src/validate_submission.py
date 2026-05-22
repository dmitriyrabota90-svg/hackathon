import json
from pathlib import Path
from typing import Any

import pandas as pd

from . import config
from .parsing import parse_factors


def _as_bool_string(value: object) -> str:
    return str(value).strip()


def _parse_battle_factors(value: object) -> set[str]:
    if value is None or pd.isna(value):
        return set()
    text = str(value).strip()
    if text in {"", "0"}:
        return set()
    return {part.strip() for part in text.split(";") if part.strip()}


def validate_binary_submission(path: str | Path, test_df: pd.DataFrame) -> dict[str, Any]:
    submission_path = Path(path)
    result: dict[str, Any] = {
        "mode": "binary",
        "path": str(submission_path),
        "exists": submission_path.exists(),
        "valid": False,
        "errors": [],
    }
    if not submission_path.exists():
        result["errors"].append("submission file does not exist")
        return result

    submission = pd.read_csv(submission_path, keep_default_na=False)
    result["row_count"] = int(len(submission))
    result["columns"] = list(submission.columns)
    result["columns_ok"] = list(submission.columns) == ["exam_row_id", "has_contraindications"]
    result["row_count_ok"] = len(submission) == len(test_df)
    result["order_ok"] = (
        "exam_row_id" in submission.columns
        and len(submission) == len(test_df)
        and submission["exam_row_id"].tolist() == test_df["exam_row_id"].tolist()
    )
    result["nan_values"] = int(pd.read_csv(submission_path).isna().sum().sum())
    values = submission["has_contraindications"].map(_as_bool_string) if "has_contraindications" in submission else pd.Series([], dtype=str)
    result["values_ok"] = bool(values.isin(["True", "False"]).all()) if len(values) else False

    checks = ["columns_ok", "row_count_ok", "order_ok", "values_ok"]
    if result["nan_values"] != 0:
        result["errors"].append("submission contains NaN values")
    for check in checks:
        if not result[check]:
            result["errors"].append(check)
    result["valid"] = not result["errors"]
    return result


def validate_battle_submission(path: str | Path, test_df: pd.DataFrame) -> dict[str, Any]:
    submission_path = Path(path)
    result: dict[str, Any] = {
        "mode": "battle",
        "path": str(submission_path),
        "exists": submission_path.exists(),
        "valid": False,
        "errors": [],
    }
    if not submission_path.exists():
        result["errors"].append("submission file does not exist")
        return result

    submission = pd.read_csv(submission_path, keep_default_na=False)
    default_read = pd.read_csv(submission_path)
    result["row_count"] = int(len(submission))
    result["columns"] = list(submission.columns)
    result["columns_ok"] = list(submission.columns) == ["exam_row_id", "factors"]
    result["row_count_ok"] = len(submission) == len(test_df)
    result["order_ok"] = (
        "exam_row_id" in submission.columns
        and len(submission) == len(test_df)
        and submission["exam_row_id"].tolist() == test_df["exam_row_id"].tolist()
    )
    result["nan_values"] = int(default_read.isna().sum().sum())

    values = submission["factors"].astype(str) if "factors" in submission else pd.Series([], dtype=str)
    result["empty_values"] = int((values.str.strip() == "").sum())
    result["no_empty_values_ok"] = result["empty_values"] == 0
    result["spaces_after_semicolon"] = int(values.str.contains(r";\s+", regex=True).sum()) if len(values) else 0
    result["no_spaces_after_semicolon_ok"] = result["spaces_after_semicolon"] == 0

    subset_violations = 0
    if "factors" in submission.columns and len(submission) == len(test_df):
        for (_, test_row), value in zip(test_df.iterrows(), values):
            assigned = parse_factors(test_row.get("assigned_harmful_factors", ""))
            predicted = _parse_battle_factors(value)
            if not predicted <= assigned:
                subset_violations += 1
    else:
        subset_violations = -1
    result["subset_violations"] = subset_violations
    result["subset_assigned_ok"] = subset_violations == 0

    checks = [
        "columns_ok",
        "row_count_ok",
        "order_ok",
        "no_empty_values_ok",
        "no_spaces_after_semicolon_ok",
        "subset_assigned_ok",
    ]
    if result["nan_values"] != 0:
        result["errors"].append("submission contains NaN values")
    for check in checks:
        if not result[check]:
            result["errors"].append(check)
    result["valid"] = not result["errors"]
    return result


def write_submission_validation_report(
    result: dict[str, Any],
    path: str | Path = config.REPORTS_DIR / "final" / "submission_validation_report.md",
) -> None:
    report_path = Path(path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Submission Validation Report",
        "",
        f"- mode: `{result.get('mode')}`",
        f"- path: `{result.get('path')}`",
        f"- exists: `{result.get('exists')}`",
        f"- valid: `{result.get('valid')}`",
        "",
        "## Details",
        "",
        f"```json\n{json.dumps(result, ensure_ascii=False, indent=2)}\n```",
        "",
    ]
    report_path.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    from .data import load_test

    test = load_test()
    validation = validate_battle_submission(config.SUBMISSIONS_DIR / "final" / "submission_battle_public_best.csv", test)
    write_submission_validation_report(validation)
    print(json.dumps(validation, ensure_ascii=False, indent=2))
