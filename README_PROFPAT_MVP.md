# ProfPat AI MVP

## Purpose

ProfPat AI is an MVP web platform for occupational pathology workflows. It helps upload CSV/PDF files, extract patient and examination data, validate ML feature completeness, run an ML recommendation, and save the final doctor decision.

The ML model does not make the final medical decision. It only suggests possible articles, probabilities, and evidence. The occupational pathologist always makes the final decision.

## Architecture

- `frontend/`: Next.js, TypeScript, Tailwind CSS.
- `backend/`: FastAPI API.
- `backend/app/parsers/`: CSV/PDF parser services.
- `backend/app/validators/`: feature completeness validation.
- `backend/app/ml/`: feature builder, model registry, dummy model, model service.
- `backend/app/db/`: SQLAlchemy session and database initialization.
- `backend/app/models/`: SQLAlchemy ORM models.
- `backend/app/schemas/`: Pydantic schemas.
- `backend/app/services/audit_service.py`: append-only audit log.

See also `docs/architecture.md`.

## Local Run

Backend:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn backend.app.main:app --reload
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

Docker:

```bash
docker compose up --build
```

## CSV Format

| Column | Required | Type | Notes |
|---|---:|---|---|
| `age` | yes | number | patient age |
| `sex` | yes | string | patient sex |
| `profession` | yes | string | job/profession |
| `harmful_factors` | yes | list | values separated by `;` |
| `work_experience_years` | no | number | work experience |
| `blood_pressure_systolic` | no | number | systolic BP |
| `blood_pressure_diastolic` | no | number | diastolic BP |
| `glucose` | no | number | glucose |
| `cholesterol` | no | number | cholesterol |
| `hearing_loss` | no | boolean | true/false |
| `vision_status` | no | string | vision status |
| `neurologist_conclusion` | no | string | neurologist conclusion |
| `psychiatrist_conclusion` | no | string | psychiatrist conclusion |
| `narcologist_conclusion` | no | string | narcologist conclusion |
| `lab_abnormalities` | no | list | values separated by `;` |
| `diagnosis_codes` | no | list | values separated by `;` |

Example:

```csv
full_name,age,sex,profession,work_experience_years,harmful_factors,hearing_loss,diagnosis_codes
Ivanov Ivan,45,M,Machine operator,12,noise,true,H90
```

## PDF Limitations

- Text-based PDFs are supported.
- Scanned PDFs return `requires_ocr`.
- OCR is represented by a stub service and can be connected later.
- The system does not invent data that it cannot extract.

## Replacing The Dummy Model

Replace the active model in `backend/app/ml/model_registry.py`.

Expected model interface:

```python
predict_articles(features: dict) -> dict
```

Expected prediction format:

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

The API response keeps frontend compatibility by exposing `predicted_articles`.

## MVP Limitations

- No real authentication.
- No production OCR.
- No EGISZ integration.
- No qualified electronic signature.
- The dummy model is not a medical model.
- SQLite is used only for MVP.

## Next Steps

- PostgreSQL.
- Alembic migrations.
- Keycloak.
- OCR.
- Real ML model.
- MLflow.
- SHAP/explainability.
- PDF export.
- User roles.
- Backups.
- Patient access logging.
