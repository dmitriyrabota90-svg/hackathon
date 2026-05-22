import pickle

import pandas as pd

from . import config
from .data import load_test
from .predict import validate_submission
from .train_binary_medical_tokens import MedicalTokenTfidfModel, _catboost_scores


ENSEMBLE_WEIGHT_TFIDF = 0.5
THRESHOLD = 0.5


def _load_models() -> tuple[MedicalTokenTfidfModel, object]:
    with config.MEDICAL_TOKENS_TFIDF_MODEL_PATH.open("rb") as f:
        tfidf_model = pickle.load(f)
    with config.MEDICAL_TOKENS_CATBOOST_MODEL_PATH.open("rb") as f:
        catboost_model = pickle.load(f)
    return tfidf_model, catboost_model


def predict_binary(test: pd.DataFrame) -> list[bool]:
    tfidf_model, catboost_model = _load_models()
    tfidf_scores = tfidf_model.predict_normalized_scores(test)
    catboost_scores = _catboost_scores(catboost_model, test)
    predictions = []
    for tfidf_score, catboost_score in zip(tfidf_scores, catboost_scores):
        score = ENSEMBLE_WEIGHT_TFIDF * tfidf_score + (1.0 - ENSEMBLE_WEIGHT_TFIDF) * catboost_score
        predictions.append(bool(score >= THRESHOLD))
    return predictions


def main() -> None:
    test = load_test()
    submission = pd.DataFrame(
        {
            "exam_row_id": test["exam_row_id"],
            "has_contraindications": predict_binary(test),
        }
    )
    validate_submission(test, submission)
    final_dir = config.SUBMISSIONS_DIR / "final"
    final_dir.mkdir(parents=True, exist_ok=True)
    output_path = final_dir / "submission_binary_public_best.csv"
    submission.to_csv(output_path, index=False)
    print(f"Saved {output_path}")


if __name__ == "__main__":
    main()
