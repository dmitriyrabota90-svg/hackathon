import pickle
from collections import Counter
from pathlib import Path

import pandas as pd

from . import config
from .data import load_test
from .factor_dataset import make_factor_dataset
from .parsing import parse_assigned_factors
from .predict_battle_final import (
    BATTLE_BINARY_GATE_PATH,
    battle_stats,
    format_battle_factors,
    load_public_best_binary_gate,
    parse_battle_factors,
    validate_battle_submission,
)
from .predict_factors import _load_factor_thresholds
from .train_factor_model import _factor_scores


BATTLE_PUBLIC_BEST_PATH = config.SUBMISSIONS_DIR / "final" / "submission_battle_public_best.csv"
TOP1_RESCUE_PATH = config.SUBMISSIONS_DIR / "final" / "submission_battle_binary_gate_top1_rescue.csv"
SOFT_THRESHOLD_PATH = config.SUBMISSIONS_DIR / "final" / "submission_battle_binary_gate_soft_threshold.csv"
TOP2_CLEANUP_PATH = config.SUBMISSIONS_DIR / "final" / "submission_battle_binary_gate_top2_cleanup.csv"
TOP1_ONLY_PATH = config.SUBMISSIONS_DIR / "final" / "submission_battle_binary_gate_top1_only.csv"
SNAPSHOT_PATH = config.REPORTS_DIR / "battle_public_best_snapshot.md"
CANDIDATES_REPORT_PATH = config.REPORTS_DIR / "battle_binary_gate_candidates_report.md"


def _threshold_for(factor: str, threshold_config: dict, soften: float = 0.0) -> float:
    thresholds = threshold_config.get("thresholds", {})
    default = float(threshold_config.get("default_threshold", 0.8))
    return max(0.05, float(thresholds.get(factor, default)) - soften)


def _score_maps(test: pd.DataFrame, artifact: dict) -> dict[int, dict[str, float]]:
    pairwise = make_factor_dataset(test, is_train=False)
    scores = _factor_scores(artifact["factor_model"], pairwise)
    result: dict[int, dict[str, float]] = {int(exam_id): {} for exam_id in test["exam_row_id"]}
    for row, score in zip(pairwise.itertuples(index=False), scores):
        result[int(row.exam_row_id)][str(row.candidate_factor)] = float(score)
    return result


def _assigned_maps(test: pd.DataFrame) -> dict[int, set[str]]:
    return {int(row["exam_row_id"]): parse_assigned_factors(row) for _, row in test.iterrows()}


def _sets_to_submission(test: pd.DataFrame, pred_sets: list[set[str]], path: Path) -> pd.DataFrame:
    submission = pd.DataFrame(
        {
            "exam_row_id": test["exam_row_id"],
            "factors": [format_battle_factors(factors) for factors in pred_sets],
        }
    )
    validation = validate_battle_submission(test, submission)
    if not validation["valid"]:
        raise ValueError(f"Invalid submission {path}: {validation}")
    path.parent.mkdir(parents=True, exist_ok=True)
    submission.to_csv(path, index=False)
    return submission


def _base_sets(test: pd.DataFrame, score_maps: dict[int, dict[str, float]], threshold_config: dict, binary_gate: list[bool]) -> list[set[str]]:
    assigned = _assigned_maps(test)
    rows = []
    for exam_id, is_binary_positive in zip(test["exam_row_id"], binary_gate):
        exam_id = int(exam_id)
        if not is_binary_positive:
            rows.append(set())
            continue
        selected = {
            factor
            for factor, score in score_maps.get(exam_id, {}).items()
            if factor in assigned[exam_id] and score >= _threshold_for(factor, threshold_config)
        }
        rows.append(selected)
    return rows


def _top_factors(exam_id: int, assigned: set[str], score_maps: dict[int, dict[str, float]], limit: int) -> set[str]:
    ranked = sorted(
        ((factor, score) for factor, score in score_maps.get(exam_id, {}).items() if factor in assigned),
        key=lambda item: item[1],
        reverse=True,
    )
    return {factor for factor, _ in ranked[:limit]}


def candidate_top1_rescue(test: pd.DataFrame, base_sets: list[set[str]], score_maps: dict[int, dict[str, float]], binary_gate: list[bool]) -> list[set[str]]:
    assigned = _assigned_maps(test)
    result = []
    for exam_id, is_binary_positive, factors in zip(test["exam_row_id"], binary_gate, base_sets):
        exam_id = int(exam_id)
        if not is_binary_positive:
            result.append(set())
        elif factors:
            result.append(set(factors))
        else:
            result.append(_top_factors(exam_id, assigned[exam_id], score_maps, 1))
    return result


def candidate_soft_threshold(test: pd.DataFrame, score_maps: dict[int, dict[str, float]], threshold_config: dict, binary_gate: list[bool]) -> list[set[str]]:
    assigned = _assigned_maps(test)
    result = []
    for exam_id, is_binary_positive in zip(test["exam_row_id"], binary_gate):
        exam_id = int(exam_id)
        if not is_binary_positive:
            result.append(set())
            continue
        selected = {
            factor
            for factor, score in score_maps.get(exam_id, {}).items()
            if factor in assigned[exam_id] and score >= _threshold_for(factor, threshold_config, soften=0.05)
        }
        result.append(selected)
    return result


def candidate_topk_cleanup(test: pd.DataFrame, base_sets: list[set[str]], score_maps: dict[int, dict[str, float]], limit: int) -> list[set[str]]:
    assigned = _assigned_maps(test)
    result = []
    for exam_id, factors in zip(test["exam_row_id"], base_sets):
        exam_id = int(exam_id)
        if len(factors) <= limit:
            result.append(set(factors))
        else:
            result.append(_top_factors(exam_id, assigned[exam_id] & factors, score_maps, limit))
    return result


def _factor_sets(submission: pd.DataFrame) -> list[set[str]]:
    return [parse_battle_factors(value) for value in submission["factors"]]


def _candidate_stats(name: str, path: Path, submission: pd.DataFrame, public_best_sets: list[set[str]]) -> dict[str, object]:
    stats = battle_stats(submission)
    candidate_sets = _factor_sets(submission)
    diff_count = sum(1 for base, candidate in zip(public_best_sets, candidate_sets) if base != candidate)
    became_zero = sum(1 for base, candidate in zip(public_best_sets, candidate_sets) if base and not candidate)
    got_additional = sum(1 for base, candidate in zip(public_best_sets, candidate_sets) if bool(candidate - base))
    stats.update(
        {
            "candidate": name,
            "file": str(path),
            "changed_rows_vs_public_best": diff_count,
            "became_zero_rows": became_zero,
            "rows_with_added_factor": got_additional,
        }
    )
    return stats


def _write_snapshot(public_best: pd.DataFrame) -> None:
    stats = battle_stats(public_best)
    lines = [
        "# Battle Public Best Snapshot",
        "",
        "- File: `submissions/final/submission_battle_public_best.csv`",
        "- Source: `submissions/final/submission_battle_binary_gate.csv`",
        "- Public score: `0.55385`",
        f"- Positive rows: `{stats['rows_with_factors']}`",
        f"- Positive share: `{float(stats['positive_share']):.6f}`",
        f"- Avg factors per positive row: `{float(stats['avg_factors_per_positive_row']):.6f}`",
        f"- Top predicted factors: `{stats['top_predicted_factors']}`",
        "",
        "This snapshot freezes the binary-gated battle submission. Frozen binary public-best models and submissions are not changed.",
    ]
    SNAPSHOT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_report(rows: list[dict[str, object]], validations: list[dict[str, object]]) -> None:
    stats_df = pd.DataFrame(rows)
    validation_df = pd.DataFrame(validations)
    lines = [
        "# Battle binary gate candidates report",
        "",
        "Base public-best: `submission_battle_binary_gate.csv`, public score `0.55385`.",
        "",
        "## Candidate stats",
        stats_df[
            [
                "candidate",
                "file",
                "rows_with_factors",
                "positive_share",
                "avg_factors_per_positive_row",
                "changed_rows_vs_public_best",
                "became_zero_rows",
                "rows_with_added_factor",
                "top_predicted_factors",
            ]
        ].to_markdown(index=False),
        "",
        "## Validation",
        validation_df.to_markdown(index=False),
        "",
        "## Upload recommendation",
        "",
        "1. `submission_battle_binary_gate_top2_cleanup.csv` first: public-best has rows with many factors, so reducing 3+ factor rows is the lowest-risk Jaccard cleanup.",
        "2. `submission_battle_binary_gate_soft_threshold.csv` second: tests whether a small within-gate recall lift helps without increasing binary positives.",
        "3. `submission_battle_binary_gate_top1_rescue.csv` third only if there are many binary-positive/factor-empty rows.",
        "4. `submission_battle_binary_gate_top1_only.csv` is risky: use only if leaderboard strongly rewards removing extra factors.",
    ]
    CANDIDATES_REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    test = load_test()
    config.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    (config.SUBMISSIONS_DIR / "final").mkdir(parents=True, exist_ok=True)

    public_best = pd.read_csv(BATTLE_BINARY_GATE_PATH, keep_default_na=False)
    validation = validate_battle_submission(test, public_best)
    if not validation["valid"]:
        raise ValueError(f"Current battle binary gate is invalid: {validation}")
    public_best.to_csv(BATTLE_PUBLIC_BEST_PATH, index=False)
    _write_snapshot(public_best)

    with config.FACTOR_MODEL_PATH.open("rb") as f:
        artifact = pickle.load(f)
    threshold_config = _load_factor_thresholds()
    if threshold_config is None:
        raise FileNotFoundError(f"Missing threshold config: {config.FACTOR_THRESHOLDS_PATH}")

    score_maps = _score_maps(test, artifact)
    binary_gate = load_public_best_binary_gate(test)
    base_sets = _base_sets(test, score_maps, threshold_config, binary_gate)
    public_best_sets = _factor_sets(public_best)

    candidates = [
        ("top1_rescue", TOP1_RESCUE_PATH, candidate_top1_rescue(test, base_sets, score_maps, binary_gate)),
        ("soft_threshold", SOFT_THRESHOLD_PATH, candidate_soft_threshold(test, score_maps, threshold_config, binary_gate)),
        ("top2_cleanup", TOP2_CLEANUP_PATH, candidate_topk_cleanup(test, base_sets, score_maps, limit=2)),
        ("top1_only", TOP1_ONLY_PATH, candidate_topk_cleanup(test, base_sets, score_maps, limit=1)),
    ]

    stats_rows = []
    validation_rows = []
    for name, path, pred_sets in candidates:
        submission = _sets_to_submission(test, pred_sets, path)
        stats_rows.append(_candidate_stats(name, path, submission, public_best_sets))
        validation_rows.append({"candidate": name, "file": str(path), **validate_battle_submission(test, submission)})

    _write_report(stats_rows, validation_rows)
    print(f"Frozen public best: {BATTLE_PUBLIC_BEST_PATH}")
    print(pd.DataFrame(stats_rows).to_string(index=False))
    print(pd.DataFrame(validation_rows).to_string(index=False))


if __name__ == "__main__":
    main()
