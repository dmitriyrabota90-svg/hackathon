# Public-best ensemble snapshot

- Fixed at: `2026-05-17 00:24:21 +03:00`
- Public score: `0.59948`
- Submission: `submissions/submission_binary_ensemble.csv`
- Ensemble weight: `0.5` tuned TF-IDF / `0.5` CatBoost
- Threshold: `0.5`

## Local Validation Metrics

| precision | recall | F1 | predicted_true_share | TN | FP | FN | TP |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.658768 | 0.609649 | 0.633257 | 0.042429 | 4673 | 72 | 89 | 139 |

## Snapshot Files

- `models/public_best_ensemble/tuned_binary_model.pkl`
- `models/public_best_ensemble/catboost_binary.pkl`
- `models/public_best_ensemble/ensemble_config.json`
- `models/public_best_ensemble/binary_ensemble_report.md`
- `submissions/public_best/submission_binary_ensemble.csv`

The original public-best artifacts were not overwritten.
