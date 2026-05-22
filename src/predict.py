import pickle

import pandas as pd

from . import config
from .data import load_test


def validate_submission(test: pd.DataFrame, submission: pd.DataFrame) -> None:
    assert list(submission.columns) == ["exam_row_id", "has_contraindications"]
    assert len(submission) == len(test)
    assert submission["exam_row_id"].tolist() == test["exam_row_id"].tolist()
    assert submission["has_contraindications"].isna().sum() == 0
    assert set(submission["has_contraindications"].unique()) <= {True, False}


def main() -> None:
    test = load_test()
    with config.MODEL_PATH.open("rb") as f:
        model = pickle.load(f)

    predictions = model.predict_bool(test)
    submission = pd.DataFrame(
        {
            "exam_row_id": test["exam_row_id"],
            "has_contraindications": [bool(value) for value in predictions],
        }
    )
    validate_submission(test, submission)
    config.SUBMISSIONS_DIR.mkdir(parents=True, exist_ok=True)
    submission.to_csv(config.SUBMISSION_PATH, index=False)
    print(f"Saved {config.SUBMISSION_PATH}")


if __name__ == "__main__":
    main()
