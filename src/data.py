from pathlib import Path

import pandas as pd

from . import config


def load_train() -> pd.DataFrame:
    return pd.read_csv(config.TRAIN_PATH)


def load_test() -> pd.DataFrame:
    return pd.read_csv(config.TEST_PATH)


def load_truth() -> pd.DataFrame:
    return pd.read_csv(config.TRUTH_PATH)


def load_example_submission() -> pd.DataFrame:
    return pd.read_csv(config.EXAMPLE_SUBMISSION_PATH)


def _file_info(path: Path) -> str:
    return f"- `{path.relative_to(config.ROOT_DIR)}`: {path.stat().st_size:,} bytes"


def validate_data() -> dict[str, object]:
    train = load_train()
    test = load_test()
    truth = load_truth()
    example = load_example_submission()

    checks = {
        "train_shape": train.shape,
        "test_shape": test.shape,
        "truth_shape": truth.shape,
        "example_shape": example.shape,
        "train_columns": list(train.columns),
        "test_columns": list(test.columns),
        "truth_columns": list(truth.columns),
        "example_columns": list(example.columns),
        "train_missing": train.isna().sum().to_dict(),
        "test_missing": test.isna().sum().to_dict(),
        "truth_missing": truth.isna().sum().to_dict(),
        "example_missing": example.isna().sum().to_dict(),
        "train_exam_duplicates": int(train["exam_row_id"].duplicated().sum()),
        "test_exam_duplicates": int(test["exam_row_id"].duplicated().sum()),
        "truth_exam_duplicates": int(truth["exam_row_id"].duplicated().sum()),
        "test_truth_same_ids_order": test["exam_row_id"].tolist() == truth["exam_row_id"].tolist(),
        "test_example_same_ids_order": test["exam_row_id"].tolist() == example["exam_row_id"].tolist(),
        "example_columns_ok": list(example.columns) == ["exam_row_id", "contraindicated_factors"],
        "example_row_count_ok": len(example) == len(test),
    }
    return checks


def write_data_report() -> None:
    config.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    checks = validate_data()
    lines = [
        "# Data report",
        "",
        "## Files",
        _file_info(config.TRAIN_PATH),
        _file_info(config.TEST_PATH),
        _file_info(config.TRUTH_PATH),
        _file_info(config.EXAMPLE_SUBMISSION_PATH),
        "",
        "## Shapes",
        f"- train: {checks['train_shape']}",
        f"- test: {checks['test_shape']}",
        f"- truth: {checks['truth_shape']}",
        f"- example_submission: {checks['example_shape']}",
        "",
        "## Columns",
        f"- train: `{checks['train_columns']}`",
        f"- test: `{checks['test_columns']}`",
        f"- truth: `{checks['truth_columns']}`",
        f"- example_submission: `{checks['example_columns']}`",
        "",
        "## Missing values",
        f"- train: `{checks['train_missing']}`",
        f"- test: `{checks['test_missing']}`",
        f"- truth: `{checks['truth_missing']}`",
        f"- example_submission: `{checks['example_missing']}`",
        "",
        "## ID and format checks",
        f"- train duplicate `exam_row_id`: {checks['train_exam_duplicates']}",
        f"- test duplicate `exam_row_id`: {checks['test_exam_duplicates']}",
        f"- truth duplicate `exam_row_id`: {checks['truth_exam_duplicates']}",
        f"- test/truth ids match and preserve order: {checks['test_truth_same_ids_order']}",
        f"- test/example ids match and preserve order: {checks['test_example_same_ids_order']}",
        f"- example columns are exactly `exam_row_id, contraindicated_factors`: {checks['example_columns_ok']}",
        f"- example row count equals test row count: {checks['example_row_count_ok']}",
    ]
    config.DATA_REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
