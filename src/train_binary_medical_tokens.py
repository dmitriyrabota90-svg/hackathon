import pickle

import pandas as pd

from ._vendor import add_local_packages

add_local_packages()

from catboost import Pool
from sklearn.model_selection import train_test_split

from . import config
from .baseline import make_binary_targets
from .binary_catboost_common import build_catboost
from .binary_tuned_common import binary_eval_row, make_binary_feature_frame
from .data import load_test, load_train
from .medical_text_normalization import SAFE_MEDICAL_TOKENS, append_safe_medical_tokens, safe_medical_tokens
from .missing_features import MISSING_CATEGORICAL_COLUMNS, MISSING_NUMERIC_COLUMNS, add_missing_features
from .predict import validate_submission
from .train_binary_missing_features import (
    ENSEMBLE_THRESHOLD,
    ENSEMBLE_WEIGHT_TFIDF,
    MISSING_CATBOOST_CATEGORICAL_COLUMNS,
    build_missing_tfidf_pipeline,
    make_missing_catboost_feature_frame,
    train_missing_catboost,
    train_missing_tfidf,
)
from .binary_tuned_common import load_json


def _load_tfidf_params() -> tuple[dict, float]:
    path = config.OPTUNA_BINARY_BEST_PARAMS_PATH
    if not path.exists():
        path = config.ROOT_DIR / "archive" / "reports" / "binary_optuna_best_params.json"
    params = load_json(path)
    threshold = float(params.pop("threshold"))
    for key in ["cv_binary_f1", "n_trials", "requested_trials", "completed_trials"]:
        params.pop(key, None)
    return params, threshold


def _load_catboost_params() -> tuple[dict, float]:
    path = config.CATBOOST_BEST_PARAMS_PATH
    if not path.exists():
        path = config.ROOT_DIR / "archive" / "reports" / "catboost_best_params.json"
    params = load_json(path)
    threshold = float(params.pop("threshold"))
    for key in ["validation_f1", "n_trials"]:
        params.pop(key, None)
    return params, threshold


def make_token_tfidf_frame(df: pd.DataFrame) -> pd.DataFrame:
    frame = add_missing_features(make_binary_feature_frame(df))
    frame["combined_text"] = frame["combined_text"].apply(append_safe_medical_tokens)
    return frame


class MedicalTokenTfidfModel:
    def __init__(self, pipeline, threshold: float, model_type: str):
        self.pipeline = pipeline
        self.threshold = threshold
        self.model_type = model_type

    def predict_scores(self, df: pd.DataFrame) -> list[float]:
        data = make_token_tfidf_frame(df)
        if hasattr(self.pipeline, "predict_proba"):
            return self.pipeline.predict_proba(data)[:, 1].tolist()
        return self.pipeline.decision_function(data).tolist()

    def predict_normalized_scores(self, df: pd.DataFrame) -> list[float]:
        scores = self.predict_scores(df)
        if self.model_type == "logistic_regression":
            return scores
        import math

        return [1.0 / (1.0 + math.exp(-float(score))) for score in scores]


def train_token_tfidf(train_df: pd.DataFrame) -> MedicalTokenTfidfModel:
    params, threshold = _load_tfidf_params()
    pipeline = build_missing_tfidf_pipeline(params)
    pipeline.fit(make_token_tfidf_frame(train_df), make_binary_targets(train_df))
    return MedicalTokenTfidfModel(pipeline=pipeline, threshold=threshold, model_type=params["model_type"])


def train_token_catboost(train_df: pd.DataFrame):
    params, threshold = _load_catboost_params()
    model = build_catboost(params, verbose=False)
    x_train = make_missing_catboost_feature_frame(train_df)
    y_train = make_binary_targets(train_df)
    model.fit(Pool(x_train, y_train, cat_features=MISSING_CATBOOST_CATEGORICAL_COLUMNS))
    return model, threshold


def _catboost_scores(model, df: pd.DataFrame) -> list[float]:
    frame = make_missing_catboost_feature_frame(df)
    return model.predict_proba(Pool(frame, cat_features=MISSING_CATBOOST_CATEGORICAL_COLUMNS))[:, 1].tolist()


def _ensemble_predictions(tfidf_scores: list[float], cat_scores: list[float]) -> list[bool]:
    return [
        ENSEMBLE_WEIGHT_TFIDF * tfidf + (1.0 - ENSEMBLE_WEIGHT_TFIDF) * cat >= ENSEMBLE_THRESHOLD
        for tfidf, cat in zip(tfidf_scores, cat_scores)
    ]


def _token_report(train: pd.DataFrame) -> pd.DataFrame:
    frame = make_binary_feature_frame(train)
    rows = []
    y = make_binary_targets(train)
    frame["target"] = y
    for token in SAFE_MEDICAL_TOKENS:
        mask = frame["combined_text"].apply(lambda text: token in safe_medical_tokens(text))
        subset = frame[mask]
        rows.append(
            {
                "token": token,
                "count": int(mask.sum()),
                "positive_count": int(subset["target"].sum()) if len(subset) else 0,
                "positive_rate": float(subset["target"].mean()) if len(subset) else 0.0,
            }
        )
    return pd.DataFrame(rows).sort_values(["positive_rate", "count"], ascending=False)


def _risk(base_share: float, experiment_share: float) -> str:
    if base_share > 0 and abs(experiment_share - base_share) / base_share > 0.10:
        return "HIGH PUBLIC RISK"
    return "normal"


def main() -> None:
    config.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    config.SUBMISSIONS_DIR.mkdir(parents=True, exist_ok=True)

    train = load_train()
    y = make_binary_targets(train)
    train_part, valid_part = train_test_split(
        train,
        test_size=0.2,
        random_state=config.RANDOM_STATE,
        stratify=y,
    )
    y_valid = make_binary_targets(valid_part)

    base_tfidf = train_missing_tfidf(train_part)
    base_cat = train_missing_catboost(train_part)
    base_pred = _ensemble_predictions(
        base_tfidf.predict_normalized_scores(valid_part),
        base_cat.predict_scores(valid_part),
    )

    token_tfidf = train_token_tfidf(train_part)
    token_cat, _ = train_token_catboost(train_part)
    token_pred = _ensemble_predictions(
        token_tfidf.predict_normalized_scores(valid_part),
        _catboost_scores(token_cat, valid_part),
    )

    rows = [
        binary_eval_row("current_public_best_missing_features_local", y_valid, base_pred),
        binary_eval_row("medical_tokens_append_only", y_valid, token_pred),
    ]
    rows[0]["risk"] = "current public-best reference"
    rows[1]["risk"] = _risk(rows[0]["predicted_true_share"], rows[1]["predicted_true_share"])
    results = pd.DataFrame(rows)
    results.to_csv(config.MEDICAL_TOKENS_RESULTS_PATH, index=False)

    full_token_tfidf = train_token_tfidf(train)
    full_token_cat, _ = train_token_catboost(train)
    with config.MEDICAL_TOKENS_TFIDF_MODEL_PATH.open("wb") as f:
        pickle.dump(full_token_tfidf, f)
    with config.MEDICAL_TOKENS_CATBOOST_MODEL_PATH.open("wb") as f:
        pickle.dump(full_token_cat, f)
    test = load_test()
    test_pred = _ensemble_predictions(
        full_token_tfidf.predict_normalized_scores(test),
        _catboost_scores(full_token_cat, test),
    )
    submission = pd.DataFrame(
        {
            "exam_row_id": test["exam_row_id"],
            "has_contraindications": [bool(value) for value in test_pred],
        }
    )
    validate_submission(test, submission)
    submission.to_csv(config.SUBMISSION_BINARY_MEDICAL_TOKENS_PATH, index=False)

    token_stats = _token_report(train)
    lines = [
        "# Medical tokens append-only experiment",
        "",
        "## Validation Comparison",
        results.to_markdown(index=False),
        "",
        "## Token Positive Rates",
        token_stats.to_markdown(index=False),
        "",
        "## Notes",
        "",
        "- Original `combined_text` is preserved.",
        "- Only safe tokens are appended.",
        "- Excluded tokens: `CONTRA_TEXT`, `NOT_FOUND`.",
        "- Model hyperparameters, ensemble weight `0.5/0.5`, and threshold `0.5` are unchanged.",
        "",
        "## Submission",
        "",
        f"- `{config.SUBMISSION_BINARY_MEDICAL_TOKENS_PATH}`",
    ]
    config.MEDICAL_TOKENS_EXPERIMENT_REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(results.to_string(index=False))
    print(f"Saved {config.MEDICAL_TOKENS_RESULTS_PATH}")
    print(f"Saved {config.MEDICAL_TOKENS_EXPERIMENT_REPORT_PATH}")
    print(f"Saved {config.MEDICAL_TOKENS_TFIDF_MODEL_PATH}")
    print(f"Saved {config.MEDICAL_TOKENS_CATBOOST_MODEL_PATH}")
    print(f"Saved {config.SUBMISSION_BINARY_MEDICAL_TOKENS_PATH}")


if __name__ == "__main__":
    main()
