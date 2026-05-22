import pickle
from collections import Counter
from pathlib import Path
from typing import Iterable

import pandas as pd

from . import config
from .data import load_test
from .parsing import parse_assigned_factors
from .predict_factors import _load_factor_thresholds, _predict_sets_with_threshold_map


BATTLE_FACTORS_ONLY_PATH = config.SUBMISSIONS_DIR / "final" / "submission_battle_factors_only.csv"
BATTLE_BINARY_GATE_PATH = config.SUBMISSIONS_DIR / "final" / "submission_battle_binary_gate.csv"
BATTLE_FINAL_PATH = config.SUBMISSIONS_DIR / "final" / "submission_battle_final.csv"
AUDIT_REPORT_PATH = config.REPORTS_DIR / "battle_submission_format_audit.md"
VALIDATION_REPORT_PATH = config.REPORTS_DIR / "battle_submission_validation.md"
STATS_REPORT_PATH = config.REPORTS_DIR / "battle_submission_stats.md"


def format_battle_factors(factors: Iterable[str]) -> str:
    cleaned = sorted({str(factor).strip() for factor in factors if str(factor).strip()})
    return ";".join(cleaned) if cleaned else "0"


def parse_battle_factors(value: object) -> set[str]:
    if value is None or pd.isna(value):
        return set()
    text = str(value).strip()
    if text in {"", "0"}:
        return set()
    return {part.strip() for part in text.split(";") if part.strip()}


def _old_factor_column(columns: list[str]) -> str | None:
    if "factors" in columns:
        return "factors"
    if "contraindicated_factors" in columns:
        return "contraindicated_factors"
    return None


def _validate_factor_subset(test: pd.DataFrame, values: pd.Series) -> bool:
    for (_, row), value in zip(test.iterrows(), values):
        if not parse_battle_factors(value) <= parse_assigned_factors(row):
            return False
    return True


def audit_existing_submissions(test: pd.DataFrame) -> str:
    paths = [
        config.SUBMISSIONS_DIR / "final" / "submission_factors_public_candidate.csv",
        config.SUBMISSIONS_DIR / "submission_factors_per_factor_threshold.csv",
    ]
    rows = []
    for path in paths:
        if not path.exists():
            rows.append({"file": str(path), "exists": False})
            continue
        raw = pd.read_csv(path, keep_default_na=False)
        default_na = pd.read_csv(path)
        factor_column = _old_factor_column(list(raw.columns))
        values = raw[factor_column] if factor_column else pd.Series([], dtype=str)
        rows.append(
            {
                "file": str(path),
                "exists": True,
                "columns": ", ".join(raw.columns),
                "row_count": len(raw),
                "row_count_ok": len(raw) == len(test),
                "order_ok": raw["exam_row_id"].tolist() == test["exam_row_id"].tolist() if "exam_row_id" in raw else False,
                "factor_column": factor_column or "MISSING",
                "has_old_column_name": "contraindicated_factors" in raw.columns,
                "empty_values": int((values.astype(str) == "").sum()) if factor_column else None,
                "nan_values_default_read": int(default_na[factor_column].isna().sum()) if factor_column else None,
                "spaces_after_semicolon": int(values.astype(str).str.contains(r";\s+", regex=True).sum()) if factor_column else None,
                "subset_assigned_ok": _validate_factor_subset(test, values) if factor_column else False,
            }
        )

    table = pd.DataFrame(rows).to_markdown(index=False)
    return "\n".join(
        [
            "# Battle submission format audit",
            "",
            "Expected battle format: `exam_row_id,factors`.",
            "",
            table,
            "",
            "## Conclusion",
            "",
            "- Existing factor submissions use the old column name or old empty-value convention.",
            "- New battle submissions must use `factors`, `0` for empty predictions, and no spaces after `;`.",
            "",
        ]
    )


def validate_battle_submission(test: pd.DataFrame, submission: pd.DataFrame) -> dict[str, object]:
    values = submission["factors"].astype(str) if "factors" in submission else pd.Series([], dtype=str)
    result = {
        "row_count": len(submission),
        "row_count_ok": len(submission) == len(test),
        "columns_ok": list(submission.columns) == ["exam_row_id", "factors"],
        "order_ok": submission["exam_row_id"].tolist() == test["exam_row_id"].tolist() if "exam_row_id" in submission else False,
        "nan_values": int(submission.isna().sum().sum()),
        "no_nan_ok": int(submission.isna().sum().sum()) == 0,
        "empty_factors": int((values == "").sum()),
        "no_empty_factors_ok": int((values == "").sum()) == 0,
        "spaces_after_semicolon": int(values.str.contains(r";\s+", regex=True).sum()),
        "no_spaces_ok": int(values.str.contains(r";\s+", regex=True).sum()) == 0,
        "only_semicolon_separator_ok": int(values.str.contains(r",|\|", regex=True).sum()) == 0,
        "subset_assigned_ok": _validate_factor_subset(test, values) if len(values) else False,
    }
    result["valid"] = all(
        bool(result[key])
        for key in [
            "row_count_ok",
            "columns_ok",
            "order_ok",
            "no_nan_ok",
            "no_empty_factors_ok",
            "no_spaces_ok",
            "only_semicolon_separator_ok",
            "subset_assigned_ok",
        ]
    )
    return result


def battle_stats(submission: pd.DataFrame) -> dict[str, object]:
    factor_sets = [parse_battle_factors(value) for value in submission["factors"]]
    positive = [factors for factors in factor_sets if factors]
    counter = Counter(factor for factors in positive for factor in factors)
    max_count = max((len(factors) for factors in factor_sets), default=0)
    max_rows = [
        int(exam_id)
        for exam_id, factors in zip(submission["exam_row_id"], factor_sets)
        if len(factors) == max_count and max_count > 0
    ][:20]
    return {
        "rows_with_factors": len(positive),
        "positive_share": len(positive) / len(submission) if len(submission) else 0.0,
        "avg_factors_per_positive_row": sum(len(factors) for factors in positive) / len(positive) if positive else 0.0,
        "top_predicted_factors": "; ".join(f"{factor}:{count}" for factor, count in counter.most_common(20)),
        "max_factors_in_row": max_count,
        "example_rows_with_max_factors": "; ".join(map(str, max_rows)),
    }


def _make_submission(test: pd.DataFrame, pred_sets: list[set[str]], path: Path) -> pd.DataFrame:
    submission = pd.DataFrame(
        {
            "exam_row_id": test["exam_row_id"],
            "factors": [format_battle_factors(factors) for factors in pred_sets],
        }
    )
    validation = validate_battle_submission(test, submission)
    if not validation["valid"]:
        raise ValueError(f"Invalid battle submission {path}: {validation}")
    path.parent.mkdir(parents=True, exist_ok=True)
    submission.to_csv(path, index=False)
    return submission


def load_public_best_binary_gate(test: pd.DataFrame) -> list[bool]:
    path = config.SUBMISSIONS_DIR / "final" / "submission_binary_public_best.csv"
    if not path.exists():
        path = config.SUBMISSION_BINARY_MEDICAL_TOKENS_PATH
    binary = pd.read_csv(path)
    if list(binary.columns) != ["exam_row_id", "has_contraindications"]:
        raise ValueError(f"Unexpected binary submission columns in {path}: {list(binary.columns)}")
    if len(binary) != len(test) or binary["exam_row_id"].tolist() != test["exam_row_id"].tolist():
        raise ValueError(f"Binary gate order/row count mismatch: {path}")
    return [str(value).strip().lower() == "true" for value in binary["has_contraindications"]]


def main() -> None:
    test = load_test()
    config.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    (config.SUBMISSIONS_DIR / "final").mkdir(parents=True, exist_ok=True)

    AUDIT_REPORT_PATH.write_text(audit_existing_submissions(test), encoding="utf-8")

    with config.FACTOR_MODEL_PATH.open("rb") as f:
        artifact = pickle.load(f)
    threshold_config = _load_factor_thresholds()
    if threshold_config is None:
        raise FileNotFoundError(f"Missing factor thresholds: {config.FACTOR_THRESHOLDS_PATH}")

    factor_sets = _predict_sets_with_threshold_map(test, artifact, threshold_config)
    factors_only = _make_submission(test, factor_sets, BATTLE_FACTORS_ONLY_PATH)

    binary_predictions = load_public_best_binary_gate(test)
    gated_sets = [factors if is_positive else set() for factors, is_positive in zip(factor_sets, binary_predictions)]
    binary_gate = _make_submission(test, gated_sets, BATTLE_BINARY_GATE_PATH)

    # Default battle final points to the safer first upload candidate: high-recall factors-only.
    factors_only.to_csv(BATTLE_FINAL_PATH, index=False)

    validations = pd.DataFrame(
        [
            {"file": str(BATTLE_FACTORS_ONLY_PATH), **validate_battle_submission(test, factors_only)},
            {"file": str(BATTLE_BINARY_GATE_PATH), **validate_battle_submission(test, binary_gate)},
            {"file": str(BATTLE_FINAL_PATH), **validate_battle_submission(test, factors_only)},
        ]
    )
    VALIDATION_REPORT_PATH.write_text(
        "\n".join(
            [
                "# Battle submission validation",
                "",
                validations.to_markdown(index=False),
                "",
            ]
        ),
        encoding="utf-8",
    )

    stats = pd.DataFrame(
        [
            {"file": str(BATTLE_FACTORS_ONLY_PATH), **battle_stats(factors_only)},
            {"file": str(BATTLE_BINARY_GATE_PATH), **battle_stats(binary_gate)},
            {"file": str(BATTLE_FINAL_PATH), **battle_stats(factors_only)},
        ]
    )
    STATS_REPORT_PATH.write_text(
        "\n".join(
            [
                "# Battle submission stats",
                "",
                stats.to_markdown(index=False),
                "",
            ]
        ),
        encoding="utf-8",
    )

    print(f"Saved {BATTLE_FACTORS_ONLY_PATH}")
    print(f"Saved {BATTLE_BINARY_GATE_PATH}")
    print(f"Saved {BATTLE_FINAL_PATH}")
    print(validations.to_string(index=False))
    print(stats.to_string(index=False))


if __name__ == "__main__":
    main()
