import pickle
from typing import Any

import pandas as pd

from ._vendor import add_local_packages

add_local_packages()

from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC

from . import config
from .baseline import train_linear_svc_baseline
from .data import load_test, load_train, load_truth
from .factor_dataset import make_factor_dataset
from .factor_features import factor_flags
from .metrics_factor import factor_metric_row
from .parsing import parse_assigned_factors, parse_target_factors
from .medical_rules import extract_rule_factor_map

try:
    from tqdm.auto import tqdm
except ImportError:  # pragma: no cover
    tqdm = lambda x, **_: x


THRESHOLDS = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.50, 0.60, 0.70, 0.80]

MANUAL_FEATURE_COLUMNS = list(factor_flags({"candidate_factor": ""}).keys())


def _ensure_dirs() -> None:
    config.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    config.MODELS_DIR.mkdir(parents=True, exist_ok=True)
    config.SUBMISSIONS_DIR.mkdir(parents=True, exist_ok=True)


def _vectorizer() -> TfidfVectorizer:
    return TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2),
        min_df=2,
        max_features=60000,
        sublinear_tf=True,
    )


def _preprocessor(use_medical_features: bool) -> ColumnTransformer:
    transformers: list[tuple[str, Any, Any]] = [("text", _vectorizer(), "combined_text_factor")]
    if use_medical_features:
        transformers.append(("medical", StandardScaler(with_mean=False), MANUAL_FEATURE_COLUMNS))
    return ColumnTransformer(transformers=transformers, remainder="drop")


def _make_pipeline(classifier: Any, use_medical_features: bool) -> Pipeline:
    return Pipeline(
        [
            ("features", _preprocessor(use_medical_features)),
            ("clf", classifier),
        ]
    )


def train_factor_logistic(pairwise_train: pd.DataFrame, use_medical_features: bool = False) -> Pipeline:
    pipeline = _make_pipeline(
        LogisticRegression(
            C=2.0,
            class_weight="balanced",
            max_iter=1000,
            random_state=config.RANDOM_STATE,
            solver="liblinear",
        ),
        use_medical_features=use_medical_features,
    )
    pipeline.fit(pairwise_train, pairwise_train["target"])
    return pipeline


def train_factor_linear_svc(pairwise_train: pd.DataFrame, use_medical_features: bool = True) -> Pipeline:
    pipeline = _make_pipeline(
        LinearSVC(class_weight="balanced", random_state=config.RANDOM_STATE, max_iter=5000),
        use_medical_features=use_medical_features,
    )
    pipeline.fit(pairwise_train, pairwise_train["target"])
    return pipeline


def _factor_scores(model: Pipeline, pairwise_df: pd.DataFrame) -> list[float]:
    if hasattr(model, "predict_proba"):
        return model.predict_proba(pairwise_df)[:, 1].tolist()
    scores = model.decision_function(pairwise_df)
    return [float(score) for score in scores]


def _factor_probabilities(model: Pipeline, pairwise_df: pd.DataFrame) -> list[float]:
    return _factor_scores(model, pairwise_df)


def _true_sets(df: pd.DataFrame) -> list[set[str]]:
    return [parse_target_factors(row) for _, row in df.iterrows()]


def _assigned_map(df: pd.DataFrame) -> dict[int, set[str]]:
    return {int(row["exam_row_id"]): parse_assigned_factors(row) for _, row in df.iterrows()}


def _binary_positive_all_assigned(df: pd.DataFrame, binary_pred: list[bool]) -> list[set[str]]:
    return [parse_assigned_factors(row) if pred else set() for pred, (_, row) in zip(binary_pred, df.iterrows())]


def assemble_factor_predictions(
    df: pd.DataFrame,
    pairwise_df: pd.DataFrame,
    factor_scores: list[float],
    threshold: float,
    include_rules: bool = True,
) -> list[set[str]]:
    assigned = _assigned_map(df)
    rule_map = extract_rule_factor_map(df) if include_rules else {}
    predicted: dict[int, set[str]] = {int(exam_id): set() for exam_id in df["exam_row_id"]}

    for row, score in zip(pairwise_df.itertuples(index=False), factor_scores):
        if float(score) >= threshold:
            predicted[int(row.exam_row_id)].add(str(row.candidate_factor))

    for exam_id in predicted:
        if include_rules:
            predicted[exam_id] |= rule_map.get(exam_id, set())
        predicted[exam_id] &= assigned.get(exam_id, set())

    return [predicted[int(exam_id)] for exam_id in df["exam_row_id"]]


def _tune_variant(
    name: str,
    valid_df: pd.DataFrame,
    pairwise_valid: pd.DataFrame,
    model: Pipeline,
    include_rules: bool,
) -> tuple[pd.DataFrame, float]:
    y_true = _true_sets(valid_df)
    scores = _factor_scores(model, pairwise_valid)
    rows = []
    for threshold in tqdm(THRESHOLDS, desc=f"tuning {name}"):
        pred = assemble_factor_predictions(valid_df, pairwise_valid, scores, threshold, include_rules=include_rules)
        row = factor_metric_row(name, y_true, pred)
        row["threshold"] = threshold
        rows.append(row)
    tuning = pd.DataFrame(rows)
    best_threshold = float(tuning.sort_values(["autonomous_score", "binary_f1"], ascending=False).iloc[0]["threshold"])
    return tuning, best_threshold


def _evaluate_variant(
    name: str,
    df: pd.DataFrame,
    pairwise_df: pd.DataFrame,
    model: Pipeline,
    threshold: float,
    include_rules: bool,
) -> dict[str, Any]:
    pred = assemble_factor_predictions(
        df,
        pairwise_df,
        _factor_scores(model, pairwise_df),
        threshold,
        include_rules=include_rules,
    )
    row = factor_metric_row(name, _true_sets(df), pred)
    row["threshold"] = threshold
    row["include_rules"] = include_rules
    return row


def _split_by_exam_id(train_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    ids = train_df["exam_row_id"].to_numpy()
    y = train_df["has_contraindications"].astype(bool).to_numpy()
    train_ids, valid_ids = train_test_split(
        ids,
        test_size=0.2,
        random_state=config.RANDOM_STATE,
        stratify=y,
    )
    train_part = train_df[train_df["exam_row_id"].isin(train_ids)].copy()
    valid_part = train_df[train_df["exam_row_id"].isin(valid_ids)].copy()
    return train_part, valid_part


def _dataset_stats(pairwise_train: pd.DataFrame) -> dict[str, Any]:
    target_counts = pairwise_train["target"].value_counts().to_dict()
    total = len(pairwise_train)
    positives = int(target_counts.get(1, 0))
    negatives = int(target_counts.get(0, 0))
    return {
        "pairwise_rows": total,
        "positive_rows": positives,
        "negative_rows": negatives,
        "positive_share": positives / total if total else 0.0,
    }


def _attach_truth(test_df: pd.DataFrame, truth_df: pd.DataFrame) -> pd.DataFrame:
    return test_df.merge(truth_df, on="exam_row_id", how="left", validate="one_to_one")


def _write_report(
    stats: dict[str, Any],
    validation_metrics: pd.DataFrame,
    local_metrics: pd.DataFrame,
    tuning: pd.DataFrame,
    best_strategy: str,
) -> None:
    best_local = local_metrics[local_metrics["model"] == best_strategy].iloc[0]
    lines = [
        "# Final factor report",
        "",
        "## What changed",
        "Сохранён binary public-best baseline для этапа 1. Для боевого этапа factor model переписан как интерпретируемый pairwise-классификатор `exam_row_id + candidate_factor`, где кандидаты берутся только из `assigned_harmful_factors`.",
        "",
        "## Added features",
        "- `medical_features.py`: степень, стадия, нарушение функции, компенсация, декомпенсация, ремиссия, `годен`, `годен вне`, `не годен`, `противопоказан`, `без противопоказаний`.",
        "- `medical_rules.py`: high-confidence извлечение явных пунктов из стандартизированных формулировок профпатолога.",
        "- `combined_text_factor`: candidate factor, assigned factors, profpathologist conclusion, MKB, health group, specialist conclusions, medical markers.",
        "",
        "## Pairwise data",
        f"- Rows: {stats['pairwise_rows']}",
        f"- Positive candidates: {stats['positive_rows']}",
        f"- Negative candidates: {stats['negative_rows']}",
        f"- Positive share: {stats['positive_share']:.6f}",
        "",
        "## Model comparison: validation",
        validation_metrics.to_markdown(index=False),
        "",
        "## Model comparison: local test",
        local_metrics.to_markdown(index=False),
        "",
        "## Threshold tuning",
        tuning.to_markdown(index=False),
        "",
        "## Best model",
        f"- Selected by validation AutonomousScore: `{best_strategy}`.",
        f"- Local Binary F1: `{float(best_local['binary_f1']):.6f}`.",
        f"- Local Jaccard positive-only: `{float(best_local['jaccard_positive_only']):.6f}`.",
        f"- Local AutonomousScore: `{float(best_local['autonomous_score']):.6f}`.",
        "",
        "## What helped",
        "Правила улучшают интерпретируемость и защищают явные случаи `вне п.`/`противопоказан п.`. Медицинские признаки делают модель ближе к логике приказа: она видит не только диагноз, но и степень, стадию, компенсацию и нарушение функции.",
        "",
        "## Remaining errors",
        "- Болезнь без формального ограничения может давать ложные срабатывания.",
        "- Строки с неявной формулировкой решения могут оставаться без выбранного factor.",
        "- Один и тот же MKB требует разных решений при разных assigned factors.",
        "",
        "## Next steps",
        "- Per-factor thresholds.",
        "- Таблицы правил `MKB/diagnosis + assigned_factor + severity -> contraindication`.",
        "- Ручные словари по частым факторам 6.1, 17, 14 и офтальмологическим/неврологическим паттернам.",
    ]
    config.FACTOR_MODEL_REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    (config.REPORTS_DIR / "final_factor_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    _ensure_dirs()
    train_df = load_train()
    test_truth_df = _attach_truth(load_test(), load_truth())
    train_part, valid_part = _split_by_exam_id(train_df)

    pairwise_train = make_factor_dataset(train_part, is_train=True)
    pairwise_valid = make_factor_dataset(valid_part, is_train=True)

    models = {
        "factor_model": (train_factor_logistic(pairwise_train, use_medical_features=False), False),
        "factor_medical_features": (train_factor_logistic(pairwise_train, use_medical_features=True), False),
        "factor_rules": (train_factor_logistic(pairwise_train, use_medical_features=False), True),
        "factor_rules_medical_features": (train_factor_logistic(pairwise_train, use_medical_features=True), True),
        "factor_rules_medical_linear_svc": (train_factor_linear_svc(pairwise_train, use_medical_features=True), True),
    }

    tuning_tables = []
    thresholds: dict[str, float] = {}
    for name, (model, include_rules) in models.items():
        if "linear_svc" in name:
            thresholds[name] = 0.0
            continue
        tuning, threshold = _tune_variant(name, valid_part, pairwise_valid, model, include_rules)
        tuning_tables.append(tuning)
        thresholds[name] = threshold
    all_tuning = pd.concat(tuning_tables, ignore_index=True)

    binary_linear = train_linear_svc_baseline(train_part)
    validation_rows = [
        factor_metric_row(
            "baseline_binary_all_assigned",
            _true_sets(valid_part),
            _binary_positive_all_assigned(valid_part, binary_linear.predict_bool(valid_part)),
        )
    ]
    for name, (model, include_rules) in models.items():
        validation_rows.append(
            _evaluate_variant(name, valid_part, pairwise_valid, model, thresholds[name], include_rules)
        )
    validation_metrics = pd.DataFrame(validation_rows)
    best_strategy = str(validation_metrics.sort_values(["autonomous_score", "binary_f1"], ascending=False).iloc[0]["model"])

    pairwise_all = make_factor_dataset(train_df, is_train=True)
    final_models = {
        "factor_model": (train_factor_logistic(pairwise_all, use_medical_features=False), False),
        "factor_medical_features": (train_factor_logistic(pairwise_all, use_medical_features=True), False),
        "factor_rules": (train_factor_logistic(pairwise_all, use_medical_features=False), True),
        "factor_rules_medical_features": (train_factor_logistic(pairwise_all, use_medical_features=True), True),
        "factor_rules_medical_linear_svc": (train_factor_linear_svc(pairwise_all, use_medical_features=True), True),
    }

    pairwise_test = make_factor_dataset(test_truth_df, is_train=True)
    binary_linear_final = train_linear_svc_baseline(train_df)
    local_rows = [
        factor_metric_row(
            "baseline_binary_all_assigned",
            _true_sets(test_truth_df),
            _binary_positive_all_assigned(test_truth_df, binary_linear_final.predict_bool(test_truth_df)),
        )
    ]
    for name, (model, include_rules) in final_models.items():
        local_rows.append(
            _evaluate_variant(name, test_truth_df, pairwise_test, model, thresholds[name], include_rules)
        )
    local_metrics = pd.DataFrame(local_rows)

    all_tuning.to_csv(config.FACTOR_THRESHOLD_TUNING_PATH, index=False)
    validation_metrics.to_csv(config.FACTOR_VALIDATION_METRICS_PATH, index=False)
    local_metrics.to_csv(config.FACTOR_LOCAL_METRICS_PATH, index=False)
    local_metrics.to_csv(config.REPORTS_DIR / "factor_model_comparison.csv", index=False)
    _write_report(_dataset_stats(pairwise_all), validation_metrics, local_metrics, all_tuning, best_strategy)

    best_model, best_include_rules = final_models[best_strategy]
    artifact = {
        "factor_model": best_model,
        "best_strategy": best_strategy,
        "best_threshold": thresholds[best_strategy],
        "include_rules": best_include_rules,
        "thresholds": thresholds,
    }
    with config.FACTOR_MODEL_PATH.open("wb") as f:
        pickle.dump(artifact, f)

    print("Pairwise rows:", len(pairwise_all))
    print("Best validation strategy:", best_strategy)
    print("Thresholds:", thresholds)
    print("Validation metrics:")
    print(validation_metrics.to_string(index=False))
    print("Local test metrics:")
    print(local_metrics.to_string(index=False))


if __name__ == "__main__":
    main()
