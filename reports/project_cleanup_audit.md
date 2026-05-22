# Project Cleanup Audit

Goal: keep a small reproducible final project for two commands:

```bash
python -m src.predict_binary_final
python -m src.predict_factors_final
```

Current binary public-best:

- `submissions/submission_binary_missing_features.csv`
- public score: `0.60204`

Previous frozen ensemble snapshot:

- `models/public_best_ensemble/`
- `submissions/public_best/submission_binary_ensemble.csv`

Battle-stage factor candidate:

- `submissions/submission_factors_per_factor_threshold.csv`
- `models/tfidf_factor_pairwise.pkl`
- `models/factor_thresholds.json`

## Dependency Check

Binary final inference needs:

- `models/missing_tfidf_binary_model.pkl`
- `models/missing_catboost_binary_model.pkl`
- `src/train_binary_missing_features.py`
- `src/missing_features.py`
- `src/binary_tuned_common.py`
- `src/binary_catboost_common.py`
- `src/baseline.py` because final binary/factor helpers use `make_binary_targets`
- `src/data.py`
- `src/features.py`
- `src/parsing.py`
- `src/medical_features.py`
- `src/predict.py` for `validate_submission`

Note: `models/missing_*` were pickled from `src.train_binary_missing_features`; that module must remain importable.

Factor final inference needs:

- `models/tfidf_factor_pairwise.pkl`
- `models/factor_thresholds.json`
- `src/predict_factors.py`
- `src/train_factor_model.py`
- `src/factor_dataset.py`
- `src/factor_features.py`
- `src/medical_features.py`
- `src/medical_rules.py`
- `src/metrics_factor.py`
- `src/data.py`
- `src/features.py`
- `src/parsing.py`

General code dependencies:

- `src/config.py`
- `src/_vendor.py`
- `src/__init__.py`

Secrets:

- `credentials.md`
- `*.ovpn`

These are intentionally not read and not moved by cleanup. They are covered by `.gitignore`.

## KEEP

Root:

- `README.md`
- `.gitignore`
- `sitecustomize.py`
- `hackathon_task.md`
- `hackathon_dataset_description.md`
- `hackathon_dataset/`
- `requirements.txt` after creation

Final source files:

- `src/__init__.py`
- `src/_vendor.py`
- `src/config.py`
- `src/data.py`
- `src/parsing.py`
- `src/features.py`
- `src/medical_features.py`
- `src/binary_tuned_common.py`
- `src/binary_catboost_common.py`
- `src/missing_features.py`
- `src/train_binary_missing_features.py` because final binary pickle depends on its classes
- `src/predict_binary_final.py` after creation
- `src/factor_dataset.py`
- `src/factor_features.py`
- `src/medical_rules.py`
- `src/metrics.py`
- `src/metrics_factor.py`
- `src/train_factor_model.py` because factor pickle/predict imports helper functions from it
- `src/predict_factors.py`
- `src/predict_factors_final.py` after creation
- `src/predict.py` because final validation helpers import from it

Final models:

- `models/public_best_ensemble/*`
- `models/tuned_binary_model.pkl`
- `models/catboost_binary.pkl`
- `models/missing_tfidf_binary_model.pkl`
- `models/missing_catboost_binary_model.pkl`
- `models/tfidf_factor_pairwise.pkl`
- `models/factor_thresholds.json`

Final submissions:

- `submissions/submission_binary_missing_features.csv`
- `submissions/public_best/submission_binary_ensemble.csv`
- `submissions/submission_factors_per_factor_threshold.csv`
- `submissions/final/submission_binary_public_best.csv` after creation
- `submissions/final/submission_factors_public_candidate.csv` after creation

Final reports:

- `reports/final/public_best_ensemble_snapshot.md`
- `reports/final/binary_ensemble_report.md`
- `reports/final/missing_features_experiment.md`
- `reports/final/final_factor_report.md`
- `reports/final/per_factor_threshold_report.md`
- `reports/final/project_cleanup_audit.md`
- `reports/project_cleanup_audit.md` as the explicitly requested audit path

## ARCHIVE

Move to `archive/reports/`:

- calibration reports and csv files
- old baseline reports
- old binary candidate reports
- old Optuna and CatBoost tuning reports/csv/json
- error-analysis reports not needed for final inference
- factor experiment reports not in final list
- EDA figures and intermediate figures
- old comparison csv files
- rule-rescue reports
- missing-values exploratory report

Move to `archive/submissions/`:

- `submissions/submission_baseline.csv`
- `submissions/submission_binary.csv`
- `submissions/submission_binary_best.csv`
- `submissions/submission_binary_calibrated_*.csv`
- `submissions/submission_binary_candidate.csv`
- `submissions/submission_binary_catboost.csv`
- `submissions/submission_binary_ensemble.csv` copy; keep snapshot copy in `submissions/public_best/`
- `submissions/submission_binary_experiment_*.csv`
- `submissions/submission_binary_improved.csv`
- `submissions/submission_binary_rule_rescue_*.csv`
- `submissions/submission_binary_tuned.csv`
- `submissions/submission_factors.csv`
- `submissions/submission_binary_missing_features.csv` copy only; original stays in place

Move to `archive/experiments/`:

- `src/analyze_binary_errors.py`
- `src/analyze_binary_medical_signals.py`
- `src/analyze_factor_patterns.py`
- `src/calibrate_binary_models.py`
- `src/eda.py`
- `src/error_analysis_binary_stage.py`
- `src/rules.py`
- `src/rules_factor.py`
- `src/rule_rescue_layer.py`
- `src/train_baseline.py`
- `src/train_binary_candidate.py`
- `src/train_binary_catboost.py`
- `src/train_binary_ensemble.py`
- `src/train_binary_tuned.py`
- `src/tune_binary_optuna.py`
- `src/tune_factor_thresholds.py`
- notebooks `notebooks/*.ipynb`

Move to `archive/experiments/models/`:

- `models/binary_candidate.pkl`
- `models/calibrated_*.pkl`
- `models/tfidf_binary_baseline.pkl`
- `models/tfidf_multilabel_baseline.pkl`
- `models/binary_public_best/`

## DELETE

Delete only generated cache/temp files:

- `src/__pycache__/`
- any other `__pycache__/`
- `.pytest_cache/` if present
- `.ipynb_checkpoints/` if present
- empty directories after moving files

## Do Not Touch

- `credentials.md`
- `*.ovpn`
- `hackathon_dataset.zip`
- `hackathon_dataset/`
- `.python_packages/`
- `.matplotlib/`
