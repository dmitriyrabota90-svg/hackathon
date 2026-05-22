import json
import math
from dataclasses import dataclass
from typing import Any

import pandas as pd

from ._vendor import add_local_packages

add_local_packages()

from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.svm import LinearSVC

from .features import add_features
from .medical_features import MEDICAL_FEATURE_COLUMNS, extract_medical_features


PROBA_THRESHOLDS = [0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50, 0.55, 0.60, 0.65, 0.70]
SVC_THRESHOLDS = [-2.0, -1.5, -1.0, -0.75, -0.5, -0.25, 0.0, 0.25, 0.5, 0.75, 1.0]


@dataclass
class TunedBinaryModel:
    pipeline: Pipeline
    threshold: float
    model_type: str

    def predict_scores(self, df: pd.DataFrame) -> list[float]:
        data = make_binary_feature_frame(df)
        if hasattr(self.pipeline, "predict_proba"):
            return self.pipeline.predict_proba(data)[:, 1].tolist()
        return self.pipeline.decision_function(data).tolist()

    def predict_bool(self, df: pd.DataFrame) -> list[bool]:
        return [score >= self.threshold for score in self.predict_scores(df)]

    def predict_normalized_scores(self, df: pd.DataFrame) -> list[float]:
        scores = self.predict_scores(df)
        if self.model_type == "logistic_regression":
            return scores
        return [1.0 / (1.0 + math.exp(-float(score))) for score in scores]


def make_binary_feature_frame(df: pd.DataFrame) -> pd.DataFrame:
    featured = add_features(df)
    medical_rows = [extract_medical_features(text) for text in featured["combined_text"]]
    medical = pd.DataFrame(medical_rows, index=featured.index)
    for column in MEDICAL_FEATURE_COLUMNS:
        featured[column] = medical[column].astype(int) if column in medical.columns else 0
    return featured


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


def build_binary_pipeline(params: dict[str, Any]) -> Pipeline:
    text_features: Any
    if params.get("use_char", False):
        text_features = FeatureUnion(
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

    if params["model_type"] == "linear_svc":
        classifier = LinearSVC(
            C=float(params["C"]),
            class_weight=params["class_weight"],
            loss="squared_hinge",
            random_state=42,
            max_iter=5000,
        )
    else:
        classifier = LogisticRegression(
            C=float(params["C"]),
            class_weight=params["class_weight"],
            solver=params["solver"],
            max_iter=3000,
            random_state=42,
            n_jobs=1 if params["solver"] == "liblinear" else None,
        )

    return Pipeline(
        [
            ("features", ColumnTransformer(transformers=transformers, remainder="drop")),
            ("clf", classifier),
        ]
    )


def threshold_grid(model_type: str) -> list[float]:
    return PROBA_THRESHOLDS if model_type == "logistic_regression" else SVC_THRESHOLDS


def scores_for_model(model: Pipeline, data: pd.DataFrame, model_type: str) -> list[float]:
    if model_type == "logistic_regression":
        return model.predict_proba(data)[:, 1].tolist()
    return model.decision_function(data).tolist()


def best_threshold_for_scores(y_true: list[bool], scores: list[float], model_type: str) -> tuple[float, float]:
    best_threshold = threshold_grid(model_type)[0]
    best_f1 = -1.0
    for threshold in threshold_grid(model_type):
        pred = [score >= threshold for score in scores]
        _, _, f1, _ = precision_recall_fscore_support(y_true, pred, average="binary", zero_division=0)
        if float(f1) > best_f1:
            best_f1 = float(f1)
            best_threshold = threshold
    return float(best_threshold), float(best_f1)


def binary_eval_row(name: str, y_true: list[bool], y_pred: list[bool]) -> dict[str, Any]:
    precision, recall, f1, _ = precision_recall_fscore_support(
        y_true, y_pred, average="binary", zero_division=0
    )
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[False, True]).ravel()
    return {
        "model": name,
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision": float(precision),
        "recall": float(recall),
        "binary_f1": float(f1),
        "predicted_true_share": float(sum(y_pred) / len(y_pred)),
        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn),
        "tp": int(tp),
    }


def save_json(path, payload: dict[str, Any]) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def load_json(path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))
