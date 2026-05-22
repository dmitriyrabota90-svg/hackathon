# ProfPat AI MVP Architecture

## Components

- **Frontend**: Next.js, TypeScript, Tailwind CSS. Provides upload, extraction result, manual input, ML prediction, doctor decision, examinations list, and audit screens.
- **Backend API**: FastAPI. Orchestrates uploads, parsing, validation, ML prediction, doctor decisions, and audit logging.
- **Parser services**: `backend/app/parsers`. CSV is parsed with pandas. PDF is parsed as a text-based PDF first. Scanned PDFs return `requires_ocr`.
- **Feature validator**: `backend/app/validators/feature_validator.py`. Checks feature completeness using the contract in `backend/app/ml/feature_requirements.py`.
- **ML service**: `backend/app/ml/model_service.py`. Builds features, validates completeness, runs the active model from `model_registry.py`, and saves prediction plus evidence.
- **Doctor decision service**: `backend/app/services/decision_service.py`. Saves the final doctor status and article-level differences between model and doctor.
- **Audit service**: `backend/app/services/audit_service.py`. Writes append-only audit events.
- **Database**: SQLite through SQLAlchemy. The DB layer is separated so PostgreSQL and Alembic can be added later.

## Data Flow

```text
CSV/PDF
-> parser
-> UploadedFile + ExtractedData
-> feature validator
-> manual input when needed
-> ML service
-> MLPrediction + MLPredictedArticle
-> DoctorDecision + DoctorDecisionArticle
-> AuditLog / history
```

## Feature Completeness

Completeness is checked by `validate_ml_features(data)`.

The API does not hardcode required fields. Requirements are declared in `backend/app/ml/feature_requirements.py`.

Validation runs:

- after CSV/PDF parsing;
- after manual field updates;
- immediately before ML prediction.

If required fields are missing, `POST /api/ml/predict/{examination_id}` returns `status = not_enough_data` and does not create a prediction.

## Real ML Model Integration

Replace the active model in `backend/app/ml/model_registry.py`.

The current registry returns `dummy_model`. A production adapter should expose:

```python
predict_articles(features: dict) -> dict
```

Expected result shape:

```json
{
  "model_version": "real-model-v1",
  "status": "requires_doctor_review",
  "warnings": [],
  "articles": [
    {
      "article_code": "...",
      "article_title": "...",
      "probability": 0.0,
      "confidence": "low|medium|high",
      "evidence": []
    }
  ]
}
```

`model_version` is persisted in `MLPrediction.model_version`.

## Why ML Is Not Final

The prediction is saved as a recommendation. It is not edited or deleted when the doctor makes a decision. The final medical status is stored separately in `DoctorDecision`.

The doctor can:

- confirm model articles;
- remove model articles;
- add manual articles;
- change final status;
- add comments and correction reasons.

## Using Doctor Corrections For Future Training

Future training data can be built from:

- `MLFeatureSet.features_json`;
- original model articles in `MLPredictedArticle`;
- final doctor articles in `DoctorDecisionArticle`;
- `DoctorDecision.final_status`;
- correction reasons and comments;
- parser and validation events from `AuditLog`.

This enables a supervised dataset: `features -> doctor_final_decision`, while keeping parser errors and model errors separable.
