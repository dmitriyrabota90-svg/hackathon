# Public Best Binary Snapshot

- Fixed at: `2026-05-17 04:12:42 +03:00`
- File: `submissions/final/submission_binary_public_best.csv`
- Source candidate: `submissions/submission_binary_medical_tokens.csv`
- Public score: `0.60309`
- Previous best: `0.60204` (`submissions/submission_binary_missing_features.csv`)
- Delta vs previous best: `+0.00105`

## What Changed

- Added append-only medical tokens to the binary TF-IDF text branch.
- Original medical text was not replaced.
- Medical tokens were appended on top of the existing `combined_text`.
- CatBoost branch, ensemble weight `0.5/0.5`, and threshold `0.5` were kept unchanged.

## Added Tokens

- `NO_CONTRA`
- `DEGREE_1`
- `DEGREE_2`
- `DEGREE_3`
- `AG_1`
- `AG_2`
- `AG_3`
- `REMISSION`
- `COMPENSATION`
- `DECOMPENSATION`
- `FUNCTION_IMPAIRMENT`
- `NO_FUNCTION_IMPAIRMENT`

## Local Validation Metrics

| model | precision | recall | F1 | predicted_true_share | confusion_matrix |
|---|---:|---:|---:|---:|---|
| previous_missing_features_best | 0.654206 | 0.614035 | 0.633484 | 0.043032 | `TN=4671 FP=74 FN=88 TP=140` |
| append_only_medical_tokens | 0.652582 | 0.609649 | 0.630385 | 0.042831 | `TN=4671 FP=74 FN=89 TP=139` |

## Frozen Artifacts

- `models/medical_tokens_tfidf_binary_model.pkl`
- `models/medical_tokens_catboost_binary_model.pkl`
- `submissions/submission_binary_medical_tokens.csv`
- `submissions/final/submission_binary_public_best.csv`

## Fallback Kept

- `submissions/submission_binary_missing_features.csv` remains available as the previous public-best fallback with score `0.60204`.
