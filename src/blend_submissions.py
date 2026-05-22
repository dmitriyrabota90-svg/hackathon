import argparse
from collections import Counter
from pathlib import Path
from typing import Iterable

import pandas as pd

from . import config
from .parsing import parse_factors


BINARY_STRATEGIES = {"majority_vote", "any_vote", "all_vote", "weighted_vote"}
BATTLE_STRATEGIES = {"factor_union", "factor_intersection", "factor_majority", "factor_weighted"}
PRESETS = {"conservative", "balanced", "aggressive"}
REPORT_PATH = config.REPORTS_DIR / "blending_report.md"
STATS_PATH = config.REPORTS_DIR / "blending_stats.csv"


def _stable_factor_sort(factors: Iterable[str]) -> list[str]:
    def key(value: str) -> tuple:
        parts: list[object] = []
        for part in value.replace(".", " . ").split():
            parts.append(int(part) if part.isdigit() else part)
        return tuple(parts)

    return sorted({factor for factor in factors if factor}, key=key)


def parse_battle_factors(value: object) -> set[str]:
    if value is None or pd.isna(value):
        return set()
    text = str(value).strip()
    if text in {"", "0"}:
        return set()
    return {part.strip() for part in text.split(";") if part.strip()}


def format_battle_factors(factors: Iterable[str]) -> str:
    clean = _stable_factor_sort(str(factor).strip() for factor in factors if str(factor).strip())
    return ";".join(clean) if clean else "0"


def _read_csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Input file does not exist: {path}")
    return pd.read_csv(path, keep_default_na=False)


def _validate_binary_frame(df: pd.DataFrame, path: Path) -> None:
    if list(df.columns) != ["exam_row_id", "has_contraindications"]:
        raise ValueError(f"{path}: expected columns exam_row_id,has_contraindications, got {list(df.columns)}")
    if pd.read_csv(path).isna().sum().sum() != 0:
        raise ValueError(f"{path}: contains NaN values")
    values = df["has_contraindications"].astype(str).str.strip()
    if not values.isin(["True", "False"]).all():
        bad = sorted(set(values[~values.isin(["True", "False"])]))
        raise ValueError(f"{path}: has_contraindications must be True/False, got {bad[:10]}")


def _validate_battle_frame(df: pd.DataFrame, path: Path) -> None:
    if list(df.columns) != ["exam_row_id", "factors"]:
        raise ValueError(f"{path}: expected columns exam_row_id,factors, got {list(df.columns)}")
    if pd.read_csv(path).isna().sum().sum() != 0:
        raise ValueError(f"{path}: contains NaN values")
    values = df["factors"].astype(str)
    if values.str.strip().eq("").any():
        raise ValueError(f"{path}: contains empty factors values; use 0")
    if values.str.contains(r";\s+", regex=True).any():
        raise ValueError(f"{path}: contains spaces after semicolon")


def _align_to_first(frames: list[pd.DataFrame], paths: list[Path]) -> list[pd.DataFrame]:
    base_ids = frames[0]["exam_row_id"].tolist()
    base_set = set(base_ids)
    aligned = [frames[0]]
    for frame, path in zip(frames[1:], paths[1:]):
        ids = frame["exam_row_id"].tolist()
        if ids == base_ids:
            aligned.append(frame)
            continue
        current_set = set(ids)
        missing = base_set - current_set
        extra = current_set - base_set
        if missing or extra:
            raise ValueError(f"{path}: exam_row_id mismatch, missing={len(missing)}, extra={len(extra)}")
        reordered = frame.set_index("exam_row_id").loc[base_ids].reset_index()
        aligned.append(reordered)
    return aligned


def load_binary_inputs(paths: list[Path]) -> list[pd.DataFrame]:
    frames = [_read_csv(path) for path in paths]
    for frame, path in zip(frames, paths):
        _validate_binary_frame(frame, path)
    return _align_to_first(frames, paths)


def load_battle_inputs(paths: list[Path]) -> list[pd.DataFrame]:
    frames = [_read_csv(path) for path in paths]
    for frame, path in zip(frames, paths):
        _validate_battle_frame(frame, path)
    return _align_to_first(frames, paths)


def _normalize_weights(count: int, weights: list[float] | None) -> list[float]:
    if not weights:
        return [1.0 / count] * count
    if len(weights) != count:
        raise ValueError(f"Expected {count} weights, got {len(weights)}")
    total = sum(weights)
    if total <= 0:
        raise ValueError("Weights sum must be positive")
    return [weight / total for weight in weights]


def blend_binary(frames: list[pd.DataFrame], strategy: str, weights: list[float] | None, threshold: float) -> pd.DataFrame:
    if strategy not in BINARY_STRATEGIES:
        raise ValueError(f"Unsupported binary strategy: {strategy}")
    votes = [frame["has_contraindications"].astype(str).str.strip().eq("True").tolist() for frame in frames]
    norm_weights = _normalize_weights(len(frames), weights)

    predictions: list[bool] = []
    for row_votes in zip(*votes):
        true_count = sum(bool(value) for value in row_votes)
        if strategy == "majority_vote":
            pred = true_count >= (len(frames) / 2)
        elif strategy == "any_vote":
            pred = true_count > 0
        elif strategy == "all_vote":
            pred = true_count == len(frames)
        else:
            score = sum(weight for weight, value in zip(norm_weights, row_votes) if value)
            pred = score >= threshold
        predictions.append(bool(pred))

    return pd.DataFrame({"exam_row_id": frames[0]["exam_row_id"], "has_contraindications": predictions})


def blend_battle(frames: list[pd.DataFrame], strategy: str, weights: list[float] | None, threshold: float) -> pd.DataFrame:
    if strategy not in BATTLE_STRATEGIES:
        raise ValueError(f"Unsupported battle strategy: {strategy}")
    factor_rows = [[parse_battle_factors(value) for value in frame["factors"]] for frame in frames]
    norm_weights = _normalize_weights(len(frames), weights)

    outputs: list[str] = []
    for row_sets in zip(*factor_rows):
        all_factors = set().union(*row_sets)
        if strategy == "factor_union":
            keep = all_factors
        elif strategy == "factor_intersection":
            keep = set.intersection(*row_sets) if row_sets else set()
        elif strategy == "factor_majority":
            min_votes = len(frames) / 2
            keep = {factor for factor in all_factors if sum(factor in factors for factors in row_sets) >= min_votes}
        else:
            keep = {
                factor
                for factor in all_factors
                if sum(weight for weight, factors in zip(norm_weights, row_sets) if factor in factors) >= threshold
            }
        outputs.append(format_battle_factors(keep))

    return pd.DataFrame({"exam_row_id": frames[0]["exam_row_id"], "factors": outputs})


def load_test_for_subset(test_path: Path | None) -> tuple[pd.DataFrame | None, list[str]]:
    warnings: list[str] = []
    if test_path is None:
        warnings.append("test-path was not provided; subset check skipped.")
        return None, warnings
    if not test_path.exists():
        warnings.append(f"test-path does not exist: {test_path}; subset check skipped.")
        return None, warnings
    return pd.read_csv(test_path), warnings


def filter_invalid_factors(submission: pd.DataFrame, test_df: pd.DataFrame | None) -> tuple[pd.DataFrame, int, list[str]]:
    warnings: list[str] = []
    if test_df is None:
        return submission, 0, warnings
    if len(submission) != len(test_df) or submission["exam_row_id"].tolist() != test_df["exam_row_id"].tolist():
        raise ValueError("test_df order/row count does not match blended submission")

    removed = 0
    cleaned_values: list[str] = []
    for value, (_, test_row) in zip(submission["factors"], test_df.iterrows()):
        assigned = parse_factors(test_row.get("assigned_harmful_factors", ""))
        predicted = parse_battle_factors(value)
        invalid = predicted - assigned
        if invalid:
            removed += len(invalid)
        cleaned_values.append(format_battle_factors(predicted & assigned))
    result = submission.copy()
    result["factors"] = cleaned_values
    if removed:
        warnings.append(f"Removed {removed} factors not present in assigned_harmful_factors.")
    return result, removed, warnings


def compute_stats(mode: str, output: pd.DataFrame, first_input: pd.DataFrame, output_path: Path, removed_invalid: int = 0) -> dict[str, object]:
    if mode == "binary":
        positives = output["has_contraindications"].astype(str).str.lower().eq("true")
        first_values = first_input["has_contraindications"].astype(str).str.lower()
        out_values = output["has_contraindications"].astype(str).str.lower()
        return {
            "output_file": str(output_path),
            "rows": len(output),
            "changed_rows_vs_first": int((first_values != out_values).sum()),
            "positive_rows": int(positives.sum()),
            "positive_share": float(positives.mean()) if len(output) else 0.0,
            "avg_factors_per_positive_row": None,
            "top_predicted_factors": "",
            "removed_invalid_factors": removed_invalid,
            "rows_with_gt1_factor": None,
            "rows_with_gt2_factor": None,
        }

    factor_sets = [parse_battle_factors(value) for value in output["factors"]]
    first_sets = [parse_battle_factors(value) for value in first_input["factors"]]
    positive_sets = [factors for factors in factor_sets if factors]
    counter = Counter(factor for factors in positive_sets for factor in factors)
    return {
        "output_file": str(output_path),
        "rows": len(output),
        "changed_rows_vs_first": sum(a != b for a, b in zip(factor_sets, first_sets)),
        "positive_rows": len(positive_sets),
        "positive_share": len(positive_sets) / len(output) if len(output) else 0.0,
        "avg_factors_per_positive_row": sum(len(factors) for factors in positive_sets) / len(positive_sets) if positive_sets else 0.0,
        "top_predicted_factors": "; ".join(f"{factor}:{count}" for factor, count in counter.most_common(20)),
        "removed_invalid_factors": removed_invalid,
        "rows_with_gt1_factor": sum(len(factors) > 1 for factors in factor_sets),
        "rows_with_gt2_factor": sum(len(factors) > 2 for factors in factor_sets),
    }


def write_reports(
    *,
    mode: str,
    input_paths: list[Path],
    strategy: str,
    weights: list[float] | None,
    threshold: float,
    output_path: Path,
    stats_rows: list[dict[str, object]],
    warnings: list[str],
    preset: str | None = None,
) -> None:
    config.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    stats_df = pd.DataFrame(stats_rows)
    stats_df.to_csv(STATS_PATH, index=False)

    best_share = None
    battle_best = config.SUBMISSIONS_DIR / "final" / "submission_battle_public_best.csv"
    if mode == "battle" and battle_best.exists():
        best = pd.read_csv(battle_best, keep_default_na=False)
        best_share = float(best["factors"].astype(str).str.strip().ne("0").mean())

    recommendation = []
    if mode == "battle":
        recommendation.extend(
            [
                "## Recommendation",
                "",
                "- Most safe blend: conservative / factor_majority, because it requires agreement between submissions.",
                "- Risky blend: aggressive / factor_union, because it can add false positive factors and new positive rows.",
                "- Avoid sending aggressive first unless there are extra leaderboard attempts.",
            ]
        )
        if best_share is not None:
            recommendation.append(f"- Current battle-best positive_share: `{best_share:.4%}`.")
            for row in stats_rows:
                diff = float(row["positive_share"]) - best_share
                recommendation.append(f"- `{Path(str(row['output_file'])).name}` positive_share diff vs battle-best: `{diff:+.4%}`.")

    def markdown_table(df: pd.DataFrame) -> list[str]:
        if df.empty:
            return ["No rows."]
        columns = list(df.columns)
        rows = ["| " + " | ".join(columns) + " |", "| " + " | ".join("---" for _ in columns) + " |"]
        for _, row in df.iterrows():
            rows.append("| " + " | ".join(str(row[column]) for column in columns) + " |")
        return rows

    lines = [
        "# Blending Report",
        "",
        f"- mode: `{mode}`",
        f"- preset: `{preset or 'none'}`",
        f"- strategy: `{strategy}`",
        f"- weights: `{weights if weights is not None else 'equal'}`",
        f"- threshold: `{threshold}`",
        f"- output file: `{output_path}`",
        "",
        "## Input files",
        "",
        *[f"- `{path}`" for path in input_paths],
        "",
        "## Warnings",
        "",
        *([f"- {warning}" for warning in warnings] if warnings else ["No warnings."]),
        "",
        "## Stats",
        "",
        *markdown_table(stats_df),
        "",
        *recommendation,
        "",
    ]
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")


def run_blend(
    *,
    mode: str,
    strategy: str,
    input_paths: list[Path],
    output_path: Path,
    weights: list[float] | None,
    threshold: float,
    test_path: Path | None,
    preset: str | None = None,
) -> dict[str, object]:
    if len(input_paths) < 2:
        raise ValueError("At least two input submissions are required")

    if mode == "binary":
        frames = load_binary_inputs(input_paths)
        output = blend_binary(frames, strategy, weights, threshold)
        removed_invalid = 0
        warnings: list[str] = []
    elif mode == "battle":
        frames = load_battle_inputs(input_paths)
        output = blend_battle(frames, strategy, weights, threshold)
        test_df, warnings = load_test_for_subset(test_path)
        output, removed_invalid, subset_warnings = filter_invalid_factors(output, test_df)
        warnings.extend(subset_warnings)
    else:
        raise ValueError(f"Unsupported mode: {mode}")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output.to_csv(output_path, index=False)
    stats = compute_stats(mode, output, frames[0], output_path, removed_invalid)
    write_reports(
        mode=mode,
        input_paths=input_paths,
        strategy=strategy,
        weights=weights,
        threshold=threshold,
        output_path=output_path,
        stats_rows=[stats],
        warnings=warnings,
        preset=preset,
    )
    return stats


def _default_battle_inputs() -> tuple[list[Path], list[str]]:
    candidates = [
        config.SUBMISSIONS_DIR / "final" / "submission_battle_public_best.csv",
        config.SUBMISSIONS_DIR / "final" / "submission_battle_binary_gate_soft_threshold.csv",
        config.SUBMISSIONS_DIR / "final" / "submission_battle_binary_gate_top1_rescue.csv",
        config.SUBMISSIONS_DIR / "final" / "submission_battle_factors_only.csv",
    ]
    existing = [path for path in candidates if path.exists()]
    missing = [f"Skipped missing input: {path}" for path in candidates if not path.exists()]
    return existing, missing


def create_default_battle_blends(test_path: Path | None) -> list[dict[str, object]]:
    inputs, warnings = _default_battle_inputs()
    if len(inputs) < 2:
        raise ValueError("Not enough existing battle inputs to create default blends")

    presets = [
        ("conservative", "factor_majority", None, 0.5, config.SUBMISSIONS_DIR / "final" / "submission_battle_blend_conservative.csv"),
        ("balanced", "factor_weighted", None, 0.45, config.SUBMISSIONS_DIR / "final" / "submission_battle_blend_balanced.csv"),
        ("aggressive", "factor_union", None, 0.5, config.SUBMISSIONS_DIR / "final" / "submission_battle_blend_aggressive.csv"),
    ]
    stats_rows: list[dict[str, object]] = []
    all_warnings = warnings[:]

    for preset, strategy, weights, threshold, output_path in presets:
        frames = load_battle_inputs(inputs)
        output = blend_battle(frames, strategy, weights, threshold)
        test_df, subset_warnings = load_test_for_subset(test_path)
        output, removed_invalid, invalid_warnings = filter_invalid_factors(output, test_df)
        output.to_csv(output_path, index=False)
        stats = compute_stats("battle", output, frames[0], output_path, removed_invalid)
        stats["preset"] = preset
        stats["strategy"] = strategy
        stats_rows.append(stats)
        all_warnings.extend(f"{preset}: {warning}" for warning in subset_warnings + invalid_warnings)

    write_reports(
        mode="battle",
        input_paths=inputs,
        strategy="preset",
        weights=None,
        threshold=0.5,
        output_path=config.SUBMISSIONS_DIR / "final",
        stats_rows=stats_rows,
        warnings=all_warnings,
        preset="default_battle_blends",
    )
    return stats_rows


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Blend ready submission CSV files without retraining models.")
    parser.add_argument("--mode", choices=["binary", "battle"], default="battle")
    parser.add_argument("--strategy", default=None)
    parser.add_argument("--preset", choices=sorted(PRESETS), default=None)
    parser.add_argument("--create-default-battle-blends", action="store_true")
    parser.add_argument("--inputs", nargs="*", default=[])
    parser.add_argument("--output", default=None)
    parser.add_argument("--weights", nargs="*", type=float, default=None)
    parser.add_argument("--threshold", type=float, default=0.5)
    parser.add_argument("--test-path", default=None)
    return parser.parse_args()


def main() -> None:
    args = _parse_args()
    test_path = Path(args.test_path) if args.test_path else None

    if args.create_default_battle_blends:
        stats = create_default_battle_blends(test_path)
        for row in stats:
            print(row)
        print(f"Saved report: {REPORT_PATH}")
        print(f"Saved stats: {STATS_PATH}")
        return

    strategy = args.strategy
    if args.preset:
        if args.mode != "battle":
            raise ValueError("Presets are supported only in battle mode")
        strategy = {"conservative": "factor_majority", "balanced": "factor_weighted", "aggressive": "factor_union"}[args.preset]
        if args.preset == "balanced" and args.threshold == 0.5:
            args.threshold = 0.45
    if strategy is None:
        strategy = "majority_vote" if args.mode == "binary" else "factor_majority"
    if args.output is None:
        raise ValueError("--output is required unless --create-default-battle-blends is used")

    stats = run_blend(
        mode=args.mode,
        strategy=strategy,
        input_paths=[Path(path) for path in args.inputs],
        output_path=Path(args.output),
        weights=args.weights,
        threshold=args.threshold,
        test_path=test_path,
        preset=args.preset,
    )
    print(stats)
    print(f"Saved output: {args.output}")
    print(f"Saved report: {REPORT_PATH}")
    print(f"Saved stats: {STATS_PATH}")


if __name__ == "__main__":
    main()
