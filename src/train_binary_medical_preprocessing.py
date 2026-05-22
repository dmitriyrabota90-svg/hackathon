from dataclasses import dataclass
from typing import Any

import pandas as pd

from ._vendor import add_local_packages

add_local_packages()

from catboost import Pool
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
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
from .binary_tuned_common import MEDICAL_FEATURE_COLUMNS, binary_eval_row, load_json
from .data import load_test, load_train
from .medical_text_normalization import (
    MEDICAL_PREPROCESSING_FEATURE_COLUMNS,
    TEXT_AUDIT_COLUMNS,
    add_medical_text_preprocessing,
    clean_text,
    normalize_medical_text,
    specialist_text,
    token_counter,
)
from .missing_features import (
    MISSING_CATEGORICAL_COLUMNS,
    MISSING_NUMERIC_COLUMNS,
    add_missing_features,
)
from .predict import validate_submission
from .train_binary_missing_features import (
    ENSEMBLE_THRESHOLD,
    ENSEMBLE_WEIGHT_TFIDF,
    MISSING_CATBOOST_CATEGORICAL_COLUMNS,
    MISSING_CATBOOST_FEATURE_COLUMNS,
    train_missing_catboost,
    train_missing_tfidf,
)


PREPROCESSING_NUMERIC_COLUMNS = (
    MEDICAL_FEATURE_COLUMNS + MISSING_NUMERIC_COLUMNS + MEDICAL_PREPROCESSING_FEATURE_COLUMNS
)
PREPROCESSING_CATEGORICAL_COLUMNS = MISSING_CATEGORICAL_COLUMNS
PREPROCESSING_CATBOOST_CATEGORICAL_COLUMNS = MISSING_CATBOOST_CATEGORICAL_COLUMNS
PREPROCESSING_CATBOOST_FEATURE_COLUMNS = (
    PREPROCESSING_CATBOOST_CATEGORICAL_COLUMNS
    + NUMERIC_COLUMNS
    + MISSING_NUMERIC_COLUMNS
    + MEDICAL_PREPROCESSING_FEATURE_COLUMNS
)


@dataclass
class MedicalPreprocessingTfidfModel:
    pipeline: Pipeline
    threshold: float
    model_type: str

    def predict_scores(self, df: pd.DataFrame) -> list[float]:
        data = make_preprocessing_tfidf_frame(df)
        if hasattr(self.pipeline, "predict_proba"):
            return self.pipeline.predict_proba(data)[:, 1].tolist()
        return self.pipeline.decision_function(data).tolist()

    def predict_normalized_scores(self, df: pd.DataFrame) -> list[float]:
        scores = self.predict_scores(df)
        if self.model_type == "logistic_regression":
            return scores
        import math

        return [1.0 / (1.0 + math.exp(-float(score))) for score in scores]


@dataclass
class MedicalPreprocessingCatBoostModel:
    model: Any
    threshold: float

    def predict_scores(self, df: pd.DataFrame) -> list[float]:
        frame = make_preprocessing_catboost_frame(df)
        pool = Pool(frame, cat_features=PREPROCESSING_CATBOOST_CATEGORICAL_COLUMNS)
        return self.model.predict_proba(pool)[:, 1].tolist()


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


def _clean_tfidf_params() -> tuple[dict[str, Any], float]:
    path = config.OPTUNA_BINARY_BEST_PARAMS_PATH
    if not path.exists():
        path = config.ROOT_DIR / "archive" / "reports" / "binary_optuna_best_params.json"
    params = load_json(path)
    threshold = float(params.pop("threshold"))
    for key in ["cv_binary_f1", "n_trials", "requested_trials", "completed_trials"]:
        params.pop(key, None)
    return params, threshold


def make_preprocessing_tfidf_frame(df: pd.DataFrame) -> pd.DataFrame:
    frame = add_medical_text_preprocessing(df)
    frame = add_missing_features(frame)
    return frame


def make_preprocessing_catboost_frame(df: pd.DataFrame) -> pd.DataFrame:
    base = make_catboost_feature_frame(df)
    extra = add_missing_features(add_medical_text_preprocessing(df))
    for column in MISSING_NUMERIC_COLUMNS + MISSING_CATEGORICAL_COLUMNS + MEDICAL_PREPROCESSING_FEATURE_COLUMNS:
        base[column] = extra[column].values
    return base[PREPROCESSING_CATBOOST_FEATURE_COLUMNS]


def build_preprocessing_tfidf_pipeline(params: dict[str, Any]) -> Pipeline:
    if params.get("use_char", False):
        text_features: Any = FeatureUnion(
            [
                ("word", _word_vectorizer(params)),
                ("char", _char_vectorizer(params)),
            ]
        )
    else:
        text_features = _word_vectorizer(params)
    transformers: list[tuple[str, Any, Any]] = [
        ("text", text_features, "combined_text"),
        ("numeric", "passthrough", PREPROCESSING_NUMERIC_COLUMNS),
        ("missing_pattern", OneHotEncoder(handle_unknown="ignore"), PREPROCESSING_CATEGORICAL_COLUMNS),
    ]
    return Pipeline(
        [
            ("features", ColumnTransformer(transformers=transformers, remainder="drop")),
            ("clf", _classifier(params)),
        ]
    )


def train_preprocessing_tfidf(train_df: pd.DataFrame) -> MedicalPreprocessingTfidfModel:
    params, threshold = _clean_tfidf_params()
    pipeline = build_preprocessing_tfidf_pipeline(params)
    pipeline.fit(make_preprocessing_tfidf_frame(train_df), make_binary_targets(train_df))
    return MedicalPreprocessingTfidfModel(pipeline=pipeline, threshold=threshold, model_type=params["model_type"])


def train_preprocessing_catboost(train_df: pd.DataFrame) -> MedicalPreprocessingCatBoostModel:
    path = config.CATBOOST_BEST_PARAMS_PATH
    if not path.exists():
        path = config.ROOT_DIR / "archive" / "reports" / "catboost_best_params.json"
    params = load_json(path)
    threshold = float(params.pop("threshold"))
    for key in ["validation_f1", "n_trials"]:
        params.pop(key, None)
    model = build_catboost(params, verbose=False)
    x_train = make_preprocessing_catboost_frame(train_df)
    y_train = make_binary_targets(train_df)
    model.fit(Pool(x_train, y_train, cat_features=PREPROCESSING_CATBOOST_CATEGORICAL_COLUMNS))
    return MedicalPreprocessingCatBoostModel(model=model, threshold=threshold)


def _ensemble_predictions(tfidf_scores: list[float], cat_scores: list[float]) -> list[bool]:
    return [
        ENSEMBLE_WEIGHT_TFIDF * tfidf + (1.0 - ENSEMBLE_WEIGHT_TFIDF) * cat >= ENSEMBLE_THRESHOLD
        for tfidf, cat in zip(tfidf_scores, cat_scores)
    ]


def _top_terms(series: pd.Series, n: int = 30) -> pd.DataFrame:
    docs = [clean_text(value).lower() for value in series if clean_text(value)]
    if not docs:
        return pd.DataFrame(columns=["term", "count"])
    vectorizer = CountVectorizer(
        lowercase=True,
        ngram_range=(1, 2),
        min_df=2,
        max_features=5000,
        token_pattern=r"(?u)\b[\w\.-]{2,}\b",
    )
    matrix = vectorizer.fit_transform(docs)
    counts = matrix.sum(axis=0).A1
    terms = vectorizer.get_feature_names_out()
    pairs = sorted(zip(terms, counts), key=lambda item: int(item[1]), reverse=True)[:n]
    return pd.DataFrame(pairs, columns=["term", "count"])


def _write_text_audit(train: pd.DataFrame) -> None:
    featured = train.copy()
    featured["specialist_conclusions_text"] = featured["specialist_conclusions"].apply(specialist_text)
    featured["combined_text"] = add_medical_text_preprocessing(train)["combined_text"]
    sections = [
        "# Text normalization candidates",
        "",
        "The audit looks for medically equivalent spellings, degree/stage variants, negations, remission/compensation wording, and function-impairment wording.",
        "",
    ]
    audit_map = {
        "profpathologist_conclusion": featured["profpathologist_conclusion"],
        "specialist_conclusions": featured["specialist_conclusions_text"],
        "mkb_description": featured["mkb_description"],
        "combined_text": featured["combined_text"],
    }
    for name, series in audit_map.items():
        temp = pd.DataFrame({name: series})
        sections.extend(
            [
                f"## {name}",
                "",
                "### Normalization tokens",
                token_counter(temp, name).to_markdown(index=False),
                "",
                "### Frequent words/phrases",
                _top_terms(series).to_markdown(index=False),
                "",
            ]
        )
    examples = pd.DataFrame(
        [
            {"raw_pattern": "АГ II / АГ 2 / гипертоническая болезнь 2 стадии", "normalized_token": "AG_2"},
            {"raw_pattern": "2 ст / 2 степень / средней степени", "normalized_token": "DEGREE_2"},
            {"raw_pattern": "без противопоказаний / противопоказания не выявлены", "normalized_token": "NO_CONTRA"},
            {"raw_pattern": "ремиссия / стойкая ремиссия", "normalized_token": "REMISSION / STABLE_REMISSION"},
            {"raw_pattern": "компенсация / компенсирован", "normalized_token": "COMPENSATION"},
            {"raw_pattern": "декомпенсация / декомпенсирован", "normalized_token": "DECOMPENSATION"},
            {"raw_pattern": "нарушение функции / без нарушения функции", "normalized_token": "FUNCTION_IMPAIRMENT / NO_FUNCTION_IMPAIRMENT"},
        ]
    )
    sections.extend(["## Candidate Mapping", examples.to_markdown(index=False), ""])
    config.TEXT_NORMALIZATION_CANDIDATES_REPORT_PATH.write_text("\n".join(sections), encoding="utf-8")


def _risk_label(base_share: float, experiment_share: float) -> str:
    if base_share > 0 and abs(experiment_share - base_share) / base_share > 0.15:
        return "HIGH PUBLIC RISK"
    return "normal"


def main() -> None:
    config.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    config.SUBMISSIONS_DIR.mkdir(parents=True, exist_ok=True)

    train = load_train()
    _write_text_audit(train)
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

    prep_tfidf = train_preprocessing_tfidf(train_part)
    prep_cat = train_preprocessing_catboost(train_part)
    prep_pred = _ensemble_predictions(
        prep_tfidf.predict_normalized_scores(valid_part),
        prep_cat.predict_scores(valid_part),
    )

    rows = [
        binary_eval_row("current_public_best_missing_features_local", y_valid, base_pred),
        binary_eval_row("medical_preprocessing", y_valid, prep_pred),
    ]
    rows[0]["risk"] = "current public-best reference"
    rows[1]["risk"] = _risk_label(rows[0]["predicted_true_share"], rows[1]["predicted_true_share"])
    results = pd.DataFrame(rows)
    results.to_csv(config.MEDICAL_PREPROCESSING_RESULTS_PATH, index=False)

    full_tfidf = train_preprocessing_tfidf(train)
    full_cat = train_preprocessing_catboost(train)
    test = load_test()
    test_pred = _ensemble_predictions(
        full_tfidf.predict_normalized_scores(test),
        full_cat.predict_scores(test),
    )
    submission = pd.DataFrame(
        {
            "exam_row_id": test["exam_row_id"],
            "has_contraindications": [bool(value) for value in test_pred],
        }
    )
    validate_submission(test, submission)
    submission.to_csv(config.SUBMISSION_BINARY_MEDICAL_PREPROCESSING_PATH, index=False)

    lines = [
        "# Medical preprocessing experiment",
        "",
        "## Validation Comparison",
        results.to_markdown(index=False),
        "",
        "## What Changed",
        "",
        "- Original text is preserved.",
        "- Additional normalized medical tokens are appended: `AG_1/2/3`, `DEGREE_1/2/3`, `NO_CONTRA`, `REMISSION`, `COMPENSATION`, `DECOMPENSATION`, `FUNCTION_IMPAIRMENT`, `NO_FUNCTION_IMPAIRMENT`.",
        "- Added numeric features: `has_degree`, `degree_value`, `has_remission`, `has_compensation`, `has_decompensation`, `has_function_impairment`, `has_no_function_impairment`, `count_mkb`, `count_diagnosis`, `count_specialists`, `len_text`.",
        "- The model family, hyperparameters, ensemble weight, and threshold are unchanged.",
        "",
        "## Submission",
        "",
        f"- `{config.SUBMISSION_BINARY_MEDICAL_PREPROCESSING_PATH}`",
    ]
    config.MEDICAL_PREPROCESSING_EXPERIMENT_REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(results.to_string(index=False))
    print(f"Saved {config.TEXT_NORMALIZATION_CANDIDATES_REPORT_PATH}")
    print(f"Saved {config.MEDICAL_PREPROCESSING_EXPERIMENT_REPORT_PATH}")
    print(f"Saved {config.SUBMISSION_BINARY_MEDICAL_PREPROCESSING_PATH}")


if __name__ == "__main__":
    main()
