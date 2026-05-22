import pickle
import json

import pandas as pd

from . import config
from .data import load_test
from .factor_dataset import make_factor_dataset
from .parsing import format_factors, parse_assigned_factors, parse_factors
from .train_factor_model import _factor_scores, assemble_factor_predictions


def _load_factor_thresholds() -> dict | None:
    if not config.FACTOR_THRESHOLDS_PATH.exists():
        return None
    return json.loads(config.FACTOR_THRESHOLDS_PATH.read_text(encoding="utf-8"))


def _predict_sets_with_threshold_map(test: pd.DataFrame, artifact: dict, threshold_config: dict) -> list[set[str]]:
    pairwise_test = make_factor_dataset(test, is_train=False)
    scores = _factor_scores(artifact["factor_model"], pairwise_test)
    thresholds = threshold_config.get("thresholds", {})
    default_threshold = float(threshold_config.get("default_threshold", 0.8))
    assigned = {int(row["exam_row_id"]): parse_assigned_factors(row) for _, row in test.iterrows()}
    predicted = {int(exam_id): set() for exam_id in test["exam_row_id"]}
    for row, score in zip(pairwise_test.itertuples(index=False), scores):
        factor = str(row.candidate_factor)
        threshold = float(thresholds.get(factor, default_threshold))
        if float(score) >= threshold:
            predicted[int(row.exam_row_id)].add(factor)
    for exam_id in predicted:
        predicted[exam_id] &= assigned.get(exam_id, set())
    return [predicted[int(exam_id)] for exam_id in test["exam_row_id"]]


def _predict_sets(test: pd.DataFrame, artifact: dict) -> list[set[str]]:
    pairwise_test = make_factor_dataset(test, is_train=False)
    scores = _factor_scores(artifact["factor_model"], pairwise_test)
    return assemble_factor_predictions(
        test,
        pairwise_test,
        scores,
        float(artifact["best_threshold"]),
        include_rules=bool(artifact["include_rules"]),
    )


def validate_factor_submission(test: pd.DataFrame, submission: pd.DataFrame) -> None:
    assert list(submission.columns) == ["exam_row_id", "contraindicated_factors"]
    assert len(submission) == len(test)
    assert submission["exam_row_id"].tolist() == test["exam_row_id"].tolist()
    assert submission["contraindicated_factors"].isna().sum() == 0
    for (_, row), pred_text in zip(test.iterrows(), submission["contraindicated_factors"]):
        predicted = parse_factors(pred_text)
        assigned = parse_assigned_factors(row)
        assert predicted <= assigned
        assert pred_text == format_factors(predicted)


def validate_binary_submission(test: pd.DataFrame, submission: pd.DataFrame) -> None:
    assert list(submission.columns) == ["exam_row_id", "has_contraindications"]
    assert len(submission) == len(test)
    assert submission["exam_row_id"].tolist() == test["exam_row_id"].tolist()
    assert submission["has_contraindications"].isna().sum() == 0
    assert set(submission["has_contraindications"].unique()) <= {True, False}


def main() -> None:
    test = load_test()
    with config.FACTOR_MODEL_PATH.open("rb") as f:
        artifact = pickle.load(f)

    pred_sets = _predict_sets(test, artifact)
    factor_submission = pd.DataFrame(
        {
            "exam_row_id": test["exam_row_id"],
            "contraindicated_factors": [format_factors(factors) for factors in pred_sets],
        }
    )
    binary_submission = pd.DataFrame(
        {
            "exam_row_id": test["exam_row_id"],
            "has_contraindications": [bool(factors) for factors in pred_sets],
        }
    )

    validate_factor_submission(test, factor_submission)
    validate_binary_submission(test, binary_submission)
    config.SUBMISSIONS_DIR.mkdir(parents=True, exist_ok=True)
    factor_submission.to_csv(config.SUBMISSION_FACTORS_PATH, index=False)
    binary_submission.to_csv(config.SUBMISSION_BINARY_IMPROVED_PATH, index=False)
    print(f"Saved {config.SUBMISSION_FACTORS_PATH}")
    print(f"Saved {config.SUBMISSION_BINARY_IMPROVED_PATH}")

    threshold_config = _load_factor_thresholds()
    if threshold_config is not None:
        per_factor_sets = _predict_sets_with_threshold_map(test, artifact, threshold_config)
        per_factor_submission = pd.DataFrame(
            {
                "exam_row_id": test["exam_row_id"],
                "contraindicated_factors": [format_factors(factors) for factors in per_factor_sets],
            }
        )
        validate_factor_submission(test, per_factor_submission)
        per_factor_submission.to_csv(config.SUBMISSION_FACTORS_PER_FACTOR_THRESHOLD_PATH, index=False)
        print(f"Saved {config.SUBMISSION_FACTORS_PER_FACTOR_THRESHOLD_PATH}")


if __name__ == "__main__":
    main()
