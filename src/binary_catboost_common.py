from dataclasses import dataclass
from typing import Any

import pandas as pd

from ._vendor import add_local_packages

add_local_packages()

from catboost import CatBoostClassifier, Pool

from .factor_features import specialist_text
from .features import add_features
from .medical_features import MEDICAL_FEATURE_COLUMNS, extract_medical_features
from .parsing import parse_assigned_factors, parse_specialist_conclusions


CATEGORICAL_COLUMNS = ["health_group", "mkb_code", "mkb_description", "assigned_harmful_factors"]
NUMERIC_COLUMNS = [
    "assigned_factor_count",
    "profpathologist_conclusion_len",
    "specialist_conclusions_len",
    "specialist_conclusion_count",
] + MEDICAL_FEATURE_COLUMNS
CATBOOST_FEATURE_COLUMNS = CATEGORICAL_COLUMNS + NUMERIC_COLUMNS


@dataclass
class CatBoostBinaryModel:
    model: CatBoostClassifier
    threshold: float

    def predict_scores(self, df: pd.DataFrame) -> list[float]:
        frame = make_catboost_feature_frame(df)
        pool = Pool(frame, cat_features=CATEGORICAL_COLUMNS)
        return self.model.predict_proba(pool)[:, 1].tolist()

    def predict_bool(self, df: pd.DataFrame) -> list[bool]:
        return [score >= self.threshold for score in self.predict_scores(df)]


def _clean_cat(value: Any) -> str:
    if pd.isna(value):
        return "missing"
    text = str(value).strip()
    return text if text else "missing"


def make_catboost_feature_frame(df: pd.DataFrame) -> pd.DataFrame:
    featured = add_features(df)
    result = pd.DataFrame(index=featured.index)
    for column in CATEGORICAL_COLUMNS:
        result[column] = featured[column].map(_clean_cat)
    result["assigned_factor_count"] = featured.apply(lambda row: len(parse_assigned_factors(row)), axis=1)
    result["profpathologist_conclusion_len"] = featured["profpathologist_conclusion"].fillna("").astype(str).str.len()
    result["specialist_conclusions_len"] = featured["specialist_conclusions"].fillna("").astype(str).str.len()
    result["specialist_conclusion_count"] = featured["specialist_conclusions"].apply(lambda value: len(parse_specialist_conclusions(value)))
    medical_rows = [extract_medical_features(text) for text in featured["combined_text"]]
    medical = pd.DataFrame(medical_rows, index=featured.index)
    for column in MEDICAL_FEATURE_COLUMNS:
        result[column] = medical[column].astype(int) if column in medical.columns else 0
    return result[CATBOOST_FEATURE_COLUMNS]


def build_catboost(params: dict[str, Any], verbose: int | bool = False) -> CatBoostClassifier:
    return CatBoostClassifier(
        loss_function="Logloss",
        eval_metric="F1",
        depth=int(params["depth"]),
        learning_rate=float(params["learning_rate"]),
        iterations=int(params["iterations"]),
        l2_leaf_reg=float(params["l2_leaf_reg"]),
        scale_pos_weight=float(params["scale_pos_weight"]),
        random_seed=42,
        verbose=verbose,
        allow_writing_files=False,
    )
