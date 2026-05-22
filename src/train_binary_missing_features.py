import pickle
from dataclasses import dataclass
from typing import Any

import pandas as pd

from ._vendor import add_local_packages

add_local_packages()

from catboost import Pool
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support
from sklearn.model_selection import train_test_split
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.svm import LinearSVC

from . import config
from .baseline import make_binary_targets
from .binary_catboost_common import (
    CATEGORICAL_COLUMNS,
    NUMERIC_COLUMNS,
    build_catboost,
    make_catboost_feature_frame,
)
from .binary_tuned_common import (
    MEDICAL_FEATURE_COLUMNS,
    binary_eval_row,
    load_json,
    make_binary_feature_frame,
)
from .data import load_test, load_train
from .missing_features import (
    MISSING_CATEGORICAL_COLUMNS,
    MISSING_INDICATOR_COLUMNS,
    MISSING_NUMERIC_COLUMNS,
    MISSING_SOURCE_COLUMNS,
    add_missing_features,
)
from .predict import validate_submission


ENSEMBLE_WEIGHT_TFIDF = 0.5
ENSEMBLE_THRESHOLD = 0.5


@dataclass
class MissingTfidfModel:
    pipeline: Pipeline
    threshold: float
    model_type: str

    def predict_scores(self, df: pd.DataFrame) -> list[float]:
        data = make_missing_tfidf_feature_frame(df)
        if hasattr(self.pipeline, "predict_proba"):
            return self.pipeline.predict_proba(data)[:, 1].tolist()
        return self.pipeline.decision_function(data).tolist()

    def predict_bool(self, df: pd.DataFrame) -> list[bool]:
        return [score >= self.threshold for score in self.predict_scores(df)]

    def predict_normalized_scores(self, df: pd.DataFrame) -> list[float]:
        scores = self.predict_scores(df)
        if self.model_type == "logistic_regression":
            return scores
        import math

        return [1.0 / (1.0 + math.exp(-float(score))) for score in scores]


@dataclass
class MissingCatBoostModel:
    model: Any
    threshold: float

    def predict_scores(self, df: pd.DataFrame) -> list[float]:
        frame = make_missing_catboost_feature_frame(df)
        pool = Pool(frame, cat_features=MISSING_CATBOOST_CATEGORICAL_COLUMNS)
        return self.model.predict_proba(pool)[:, 1].tolist()

    def predict_bool(self, df: pd.DataFrame) -> list[bool]:
        return [score >= self.threshold for score in self.predict_scores(df)]


MISSING_CATBOOST_CATEGORICAL_COLUMNS = CATEGORICAL_COLUMNS + MISSING_CATEGORICAL_COLUMNS
MISSING_CATBOOST_FEATURE_COLUMNS = MISSING_CATBOOST_CATEGORICAL_COLUMNS + NUMERIC_COLUMNS + MISSING_NUMERIC_COLUMNS


def _word_vectorizer(params: dict[str, Any]) -> TfidfVectorizer:
    return TfidfVectorizer(
        lowercase=True,
        ngram_range=tuple(params["ngram_range"]),
        min_df=int(params["min_df"]),
        max_df=float(params["max_df"]),
        sublinear_tf=bool(params["sublinear_tf"]),
        max_features=params["max_features"],
    )


def _char_vectorizer(params: dict[str, Any]) -> TfidfVectorizer:
    return TfidfVectorizer(
        analyzer="char_wb",
        ngram_range=tuple(params["char_ngram_range"]),
        min_df=2,
        sublinear_tf=True,
        max_features=int(params["char_max_features"]),
    )


def _classifier(params: dict[str, Any]):
    if params["model_type"] == "linear_svc":
        return LinearSVC(
            C=float(params["C"]),
            class_weight=params["class_weight"],
            loss="squared_hinge",
            random_state=config.RANDOM_STATE,
            max_iter=5000,
        )
    return LogisticRegression(
        C=float(params["C"]),
        class_weight=params["class_weight"],
        solver=params["solver"],
        max_iter=3000,
        random_state=config.RANDOM_STATE,
        n_jobs=1 if params["solver"] == "liblinear" else None,
    )


def make_missing_tfidf_feature_frame(df: pd.DataFrame) -> pd.DataFrame:
    return add_missing_features(make_binary_feature_frame(df))


def make_missing_catboost_feature_frame(df: pd.DataFrame) -> pd.DataFrame:
    result = make_catboost_feature_frame(df)
    missing = add_missing_features(df)
    for column in MISSING_NUMERIC_COLUMNS + MISSING_CATEGORICAL_COLUMNS:
        result[column] = missing[column].values
    return result[MISSING_CATBOOST_FEATURE_COLUMNS]


def build_missing_tfidf_pipeline(params: dict[str, Any]) -> Pipeline:
    if params.get("use_char", False):
        text_features: Any = FeatureUnion(
            [
                ("word", _word_vectorizer(params)),
                ("char", _char_vectorizer(params)),
            ]
        )
    else:
        text_features = _word_vectorizer(params)

    transformers: list[tuple[str, Any, Any]] = [("text", text_features, "combined_text")]
    if params.get("use_medical_features", False):
        transformers.append(("medical", "passthrough", MEDICAL_FEATURE_COLUMNS))
    transformers.append(("missing_numeric", "passthrough", MISSING_NUMERIC_COLUMNS))
    transformers.append(("missing_pattern", OneHotEncoder(handle_unknown="ignore"), MISSING_CATEGORICAL_COLUMNS))

    return Pipeline(
        [
            ("features", ColumnTransformer(transformers=transformers, remainder="drop")),
            ("clf", _classifier(params)),
        ]
    )


def _clean_params() -> tuple[dict[str, Any], float]:
    path = config.OPTUNA_BINARY_BEST_PARAMS_PATH
    if not path.exists():
        path = config.ROOT_DIR / "archive" / "reports" / "binary_optuna_best_params.json"
    params = load_json(path)
    threshold = float(params.pop("threshold"))
    for key in ["cv_binary_f1", "n_trials", "requested_trials", "completed_trials"]:
        params.pop(key, None)
    return params, threshold


def train_missing_tfidf(train_df: pd.DataFrame) -> MissingTfidfModel:
    params, threshold = _clean_params()
    pipeline = build_missing_tfidf_pipeline(params)
    pipeline.fit(make_missing_tfidf_feature_frame(train_df), make_binary_targets(train_df))
    return MissingTfidfModel(pipeline=pipeline, threshold=threshold, model_type=params["model_type"])


def train_missing_catboost(train_df: pd.DataFrame) -> MissingCatBoostModel:
    path = config.CATBOOST_BEST_PARAMS_PATH
    if not path.exists():
        path = config.ROOT_DIR / "archive" / "reports" / "catboost_best_params.json"
    params = load_json(path)
    threshold = float(params.pop("threshold"))
    for key in ["validation_f1", "n_trials"]:
        params.pop(key, None)
    model = build_catboost(params, verbose=False)
    x_train = make_missing_catboost_feature_frame(train_df)
    y_train = make_binary_targets(train_df)
    model.fit(Pool(x_train, y_train, cat_features=MISSING_CATBOOST_CATEGORICAL_COLUMNS))
    return MissingCatBoostModel(model=model, threshold=threshold)


def _ensemble_predictions(tfidf_scores: list[float], cat_scores: list[float]) -> list[bool]:
    return [
        ENSEMBLE_WEIGHT_TFIDF * tfidf + (1.0 - ENSEMBLE_WEIGHT_TFIDF) * cat >= ENSEMBLE_THRESHOLD
        for tfidf, cat in zip(tfidf_scores, cat_scores)
    ]


def _missing_signal_report(train: pd.DataFrame, y: list[bool]) -> str:
    data = add_missing_features(train.copy())
    data["target"] = y
    base_rate = float(data["target"].mean())
    rows = []
    for column in MISSING_SOURCE_COLUMNS:
        indicator = f"missing_{column}"
        missing = data[data[indicator] == 1]
        present = data[data[indicator] == 0]
        p_missing = float(missing["target"].mean()) if len(missing) else 0.0
        p_present = float(present["target"].mean()) if len(present) else 0.0
        odds_missing = ((missing["target"].sum() + 0.5) / ((len(missing) - missing["target"].sum()) + 0.5)) if len(missing) else 0.0
        odds_present = ((present["target"].sum() + 0.5) / ((len(present) - present["target"].sum()) + 0.5)) if len(present) else 0.0
        rows.append(
            {
                "column": column,
                "count_missing": int(len(missing)),
                "count_not_missing": int(len(present)),
                "p_true_missing": p_missing,
                "p_true_not_missing": p_present,
                "lift_missing_vs_not": p_missing / p_present if p_present > 0 else None,
                "odds_ratio": odds_missing / odds_present if odds_present > 0 else None,
            }
        )

    pattern_stats = (
        data.groupby("missing_pattern")["target"]
        .agg(["count", "mean", "sum"])
        .rename(columns={"mean": "positive_rate", "sum": "positive_count"})
        .reset_index()
    )
    by_count = pattern_stats.sort_values(["count", "positive_rate"], ascending=False).head(20)
    by_rate = pattern_stats[pattern_stats["count"] >= 10].sort_values(
        ["positive_rate", "count"], ascending=False
    ).head(20)
    missing_count_stats = (
        data.groupby("missing_count")["target"]
        .agg(["count", "mean", "sum"])
        .rename(columns={"mean": "positive_rate", "sum": "positive_count"})
        .reset_index()
    )
    any_stats = (
        data.groupby("missing_any_main_field")["target"]
        .agg(["count", "mean", "sum"])
        .rename(columns={"mean": "positive_rate", "sum": "positive_count"})
        .reset_index()
    )
    return "\n".join(
        [
            "# Missing values signal report",
            "",
            f"- Base positive rate: `{base_rate:.6f}`",
            "",
            "## Column Missing Signal",
            pd.DataFrame(rows).to_markdown(index=False),
            "",
            "## Missing Count",
            missing_count_stats.to_markdown(index=False),
            "",
            "## Missing Any Main Field",
            any_stats.to_markdown(index=False),
            "",
            "## Top Missing Patterns By Count",
            by_count.to_markdown(index=False),
            "",
            "## Top Missing Patterns By Positive Rate",
            by_rate.to_markdown(index=False),
            "",
        ]
    )


def _risk_label(base_share: float, experiment_share: float, base_f1: float, experiment_f1: float) -> str:
    if experiment_f1 > base_f1 and base_share > 0 and abs(experiment_share - base_share) / base_share > 0.20:
        return "HIGH PUBLIC RISK"
    return "normal"


def main() -> None:
    from .train_binary_ensemble import _train_catboost_on_split, _train_tuned_on_split

    config.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    config.MODELS_DIR.mkdir(parents=True, exist_ok=True)
    config.SUBMISSIONS_DIR.mkdir(parents=True, exist_ok=True)

    train = load_train()
    y = make_binary_targets(train)
    config.MISSING_VALUES_SIGNAL_REPORT_PATH.write_text(_missing_signal_report(train, y), encoding="utf-8")

    train_part, valid_part = train_test_split(
        train,
        test_size=0.2,
        random_state=config.RANDOM_STATE,
        stratify=y,
    )
    y_valid = make_binary_targets(valid_part)

    base_tfidf = _train_tuned_on_split(train_part)
    base_cat = _train_catboost_on_split(train_part)
    base_pred = _ensemble_predictions(base_tfidf.predict_normalized_scores(valid_part), base_cat.predict_scores(valid_part))

    missing_tfidf = train_missing_tfidf(train_part)
    missing_cat = train_missing_catboost(train_part)
    missing_pred = _ensemble_predictions(
        missing_tfidf.predict_normalized_scores(valid_part),
        missing_cat.predict_scores(valid_part),
    )

    rows = [
        binary_eval_row("public_best_ensemble_local", y_valid, base_pred),
        binary_eval_row("public_best_ensemble_plus_missing_indicators", y_valid, missing_pred),
    ]
    base_share = float(rows[0]["predicted_true_share"])
    base_f1 = float(rows[0]["binary_f1"])
    rows[1]["risk"] = _risk_label(base_share, float(rows[1]["predicted_true_share"]), base_f1, float(rows[1]["binary_f1"]))
    rows[0]["risk"] = "frozen public-best reference"
    results = pd.DataFrame(rows)
    results.to_csv(config.MISSING_FEATURES_EXPERIMENT_CSV_PATH, index=False)

    full_missing_tfidf = train_missing_tfidf(train)
    full_missing_cat = train_missing_catboost(train)
    with config.MISSING_TFIDF_MODEL_PATH.open("wb") as f:
        pickle.dump(full_missing_tfidf, f)
    with config.MISSING_CATBOOST_MODEL_PATH.open("wb") as f:
        pickle.dump(full_missing_cat, f)

    test = load_test()
    test_pred = _ensemble_predictions(
        full_missing_tfidf.predict_normalized_scores(test),
        full_missing_cat.predict_scores(test),
    )
    submission = pd.DataFrame(
        {
            "exam_row_id": test["exam_row_id"],
            "has_contraindications": [bool(value) for value in test_pred],
        }
    )
    validate_submission(test, submission)
    submission.to_csv(config.SUBMISSION_BINARY_MISSING_FEATURES_PATH, index=False)

    useful_lines = []
    signal = pd.read_csv(config.MISSING_FEATURES_EXPERIMENT_CSV_PATH)
    experiment = signal[signal["model"] == "public_best_ensemble_plus_missing_indicators"].iloc[0]
    if float(experiment["binary_f1"]) > base_f1:
        useful_lines.append("Local F1 improved with missing indicators.")
    else:
        useful_lines.append("Missing indicators did not improve local F1 in this controlled experiment.")
    useful_lines.append(f"Risk label: `{experiment['risk']}`.")

    report = [
        "# Missing features experiment",
        "",
        "## Validation Comparison",
        results.to_markdown(index=False),
        "",
        "## Interpretation",
        "",
        *[f"- {line}" for line in useful_lines],
        "- The experiment keeps the same ensemble weight `0.5/0.5` and threshold `0.5`; only missing indicators are added.",
        "- Frozen public-best artifacts and `submission_binary_ensemble.csv` were not overwritten.",
        "",
        "## Submission",
        "",
        f"- `{config.SUBMISSION_BINARY_MISSING_FEATURES_PATH}`",
    ]
    config.MISSING_FEATURES_EXPERIMENT_REPORT_PATH.write_text("\n".join(report) + "\n", encoding="utf-8")

    print(results.to_string(index=False))
    print(f"Saved {config.MISSING_VALUES_SIGNAL_REPORT_PATH}")
    print(f"Saved {config.MISSING_FEATURES_EXPERIMENT_REPORT_PATH}")
    print(f"Saved {config.SUBMISSION_BINARY_MISSING_FEATURES_PATH}")


if __name__ == "__main__":
    main()
