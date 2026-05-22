import argparse
import csv
import subprocess
import sys
import uuid
from datetime import datetime
from pathlib import Path

import pandas as pd

from . import config
from .data import load_test
from .validate_input_data import validate_battle_input, validate_binary_input, write_validation_report
from .validate_submission import (
    validate_battle_submission,
    validate_binary_submission,
    write_submission_validation_report,
)


LOG_PATH = config.ROOT_DIR / "logs" / "prediction_runs.csv"
BINARY_OUTPUT_PATH = config.SUBMISSIONS_DIR / "final" / "submission_binary_public_best.csv"
BATTLE_OUTPUT_PATH = config.SUBMISSIONS_DIR / "final" / "submission_battle_public_best.csv"


def _positive_stats(mode: str, output_path: Path) -> tuple[int, float]:
    if not output_path.exists():
        return 0, 0.0
    submission = pd.read_csv(output_path, keep_default_na=False)
    if mode == "binary" and "has_contraindications" in submission:
        positive_rows = int(submission["has_contraindications"].astype(str).str.lower().eq("true").sum())
    elif mode == "battle" and "factors" in submission:
        positive_rows = int(submission["factors"].astype(str).str.strip().ne("0").sum())
    else:
        positive_rows = 0
    positive_share = positive_rows / len(submission) if len(submission) else 0.0
    return positive_rows, positive_share


def _append_prediction_log(
    *,
    mode: str,
    input_rows: int,
    output_file: Path,
    model_version: str,
    positive_rows: int,
    positive_share: float,
    status: str,
) -> None:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    write_header = not LOG_PATH.exists()
    with LOG_PATH.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "run_id",
                "datetime",
                "mode",
                "input_rows",
                "output_file",
                "model_version",
                "positive_rows",
                "positive_share",
                "status",
            ],
        )
        if write_header:
            writer.writeheader()
        writer.writerow(
            {
                "run_id": str(uuid.uuid4()),
                "datetime": datetime.now().isoformat(timespec="seconds"),
                "mode": mode,
                "input_rows": input_rows,
                "output_file": str(output_file.relative_to(config.ROOT_DIR)),
                "model_version": model_version,
                "positive_rows": positive_rows,
                "positive_share": f"{positive_share:.6f}",
                "status": status,
            }
        )


def run_binary_pipeline() -> dict[str, object]:
    test = load_test()
    input_validation = validate_binary_input(test)
    write_validation_report(input_validation)

    subprocess.run([sys.executable, "-m", "src.predict_binary_final"], cwd=config.ROOT_DIR, check=True)

    submission_validation = validate_binary_submission(BINARY_OUTPUT_PATH, test)
    write_submission_validation_report(submission_validation)

    positive_rows, positive_share = _positive_stats("binary", BINARY_OUTPUT_PATH)
    status = "success" if input_validation["valid"] and submission_validation["valid"] else "validation_failed"
    _append_prediction_log(
        mode="binary",
        input_rows=len(test),
        output_file=BINARY_OUTPUT_PATH,
        model_version="binary_public_best_0.60309",
        positive_rows=positive_rows,
        positive_share=positive_share,
        status=status,
    )
    return {"input_validation": input_validation, "submission_validation": submission_validation, "status": status}


def run_battle_pipeline() -> dict[str, object]:
    test = load_test()
    input_validation = validate_battle_input(test)
    write_validation_report(input_validation)

    subprocess.run([sys.executable, "-m", "src.predict_battle_final"], cwd=config.ROOT_DIR, check=True)

    submission_validation = validate_battle_submission(BATTLE_OUTPUT_PATH, test)
    write_submission_validation_report(submission_validation)

    positive_rows, positive_share = _positive_stats("battle", BATTLE_OUTPUT_PATH)
    status = "success" if input_validation["valid"] and submission_validation["valid"] else "validation_failed"
    _append_prediction_log(
        mode="battle",
        input_rows=len(test),
        output_file=BATTLE_OUTPUT_PATH,
        model_version="battle_public_best_0.55385",
        positive_rows=positive_rows,
        positive_share=positive_share,
        status=status,
    )
    return {"input_validation": input_validation, "submission_validation": submission_validation, "status": status}


def main() -> None:
    parser = argparse.ArgumentParser(description="Run final ProfPat AI pipeline with lightweight MLOps checks.")
    parser.add_argument("--mode", choices=["binary", "battle"], required=True)
    args = parser.parse_args()

    if args.mode == "binary":
        result = run_binary_pipeline()
    else:
        result = run_battle_pipeline()

    print(f"mode={args.mode}")
    print(f"status={result['status']}")
    print(f"data_validation_report={config.REPORTS_DIR / 'final' / 'data_validation_report.md'}")
    print(f"submission_validation_report={config.REPORTS_DIR / 'final' / 'submission_validation_report.md'}")
    print(f"prediction_log={LOG_PATH}")


if __name__ == "__main__":
    main()
