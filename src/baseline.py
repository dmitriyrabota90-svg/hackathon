from dataclasses import dataclass

import pandas as pd

from ._vendor import add_local_packages

add_local_packages()

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

from .features import add_features
from .parsing import make_binary_target


@dataclass
class BinaryTextBaseline:
    pipeline: Pipeline
    threshold: float = 0.5
    model_type: str = "logistic_regression"

    def predict_scores(self, df: pd.DataFrame) -> list[float] | None:
        featured = add_features(df)
        if hasattr(self.pipeline, "predict_proba"):
            return self.pipeline.predict_proba(featured["combined_text"])[:, 1].tolist()
        if hasattr(self.pipeline, "decision_function"):
            return self.pipeline.decision_function(featured["combined_text"]).tolist()
        return None

    def predict_bool(self, df: pd.DataFrame, threshold: float | None = None) -> list[bool]:
        featured = add_features(df)
        threshold = self.threshold if threshold is None else threshold
        if hasattr(self.pipeline, "predict_proba"):
            scores = self.pipeline.predict_proba(featured["combined_text"])[:, 1]
            return [bool(score >= threshold) for score in scores]
        return [bool(value) for value in self.pipeline.predict(featured["combined_text"])]


def make_binary_targets(df: pd.DataFrame) -> list[bool]:
    if "contraindicated_factors" in df.columns:
        return [make_binary_target(value) for value in df["contraindicated_factors"]]
    if "has_contraindications" in df.columns:
        return [bool(value) for value in df["has_contraindications"]]
    raise ValueError("No binary target source found")


def _vectorizer() -> TfidfVectorizer:
    return TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2),
        min_df=2,
        max_features=50000,
        sublinear_tf=True,
    )


def train_logistic_baseline(train_df: pd.DataFrame, threshold: float = 0.5) -> BinaryTextBaseline:
    featured = add_features(train_df)
    y = make_binary_targets(featured)
    pipeline = Pipeline(
        [
            ("tfidf", _vectorizer()),
            (
                "clf",
                LogisticRegression(
                    C=2.0,
                    class_weight="balanced",
                    max_iter=1000,
                    random_state=42,
                    solver="liblinear",
                ),
            ),
        ]
    )
    pipeline.fit(featured["combined_text"], y)
    return BinaryTextBaseline(pipeline=pipeline, threshold=threshold, model_type="logistic_regression")


def train_linear_svc_baseline(train_df: pd.DataFrame) -> BinaryTextBaseline:
    featured = add_features(train_df)
    y = make_binary_targets(featured)
    pipeline = Pipeline(
        [
            ("tfidf", _vectorizer()),
            ("clf", LinearSVC(class_weight="balanced", random_state=42, max_iter=5000)),
        ]
    )
    pipeline.fit(featured["combined_text"], y)
    return BinaryTextBaseline(pipeline=pipeline, threshold=0.0, model_type="linear_svc")
