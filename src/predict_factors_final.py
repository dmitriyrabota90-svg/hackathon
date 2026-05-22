import pickle

import pandas as pd

from . import config
from .data import load_test
from .parsing import format_factors
from .predict_factors import (
    _load_factor_thresholds,
    _predict_sets_with_threshold_map,
    validate_factor_submission,
)


def main() -> None:
    test = load_test()
    with config.FACTOR_MODEL_PATH.open("rb") as f:
        artifact = pickle.load(f)
    threshold_config = _load_factor_thresholds()
    if threshold_config is None:
        raise FileNotFoundError(f"Missing factor thresholds: {config.FACTOR_THRESHOLDS_PATH}")

    pred_sets = _predict_sets_with_threshold_map(test, artifact, threshold_config)
    submission = pd.DataFrame(
        {
            "exam_row_id": test["exam_row_id"],
            "contraindicated_factors": [format_factors(factors) for factors in pred_sets],
        }
    )
    validate_factor_submission(test, submission)
    final_dir = config.SUBMISSIONS_DIR / "final"
    final_dir.mkdir(parents=True, exist_ok=True)
    output_path = final_dir / "submission_factors_public_candidate.csv"
    submission.to_csv(output_path, index=False)
    print(f"Saved {output_path}")


if __name__ == "__main__":
    main()
