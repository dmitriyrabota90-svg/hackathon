from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from backend.app.db.session import get_db
from backend.app.ml.model_service import run_prediction


router = APIRouter(tags=["ml"])


@router.post("/ml/predict/{examination_id}")
def predict(examination_id: int, db: Session = Depends(get_db)):
    status_code, payload = run_prediction(db, examination_id)
    if status_code != 200:
        return JSONResponse(status_code=status_code, content=payload)
    return payload


@router.post("/examinations/{examination_id}/ml-analysis")
def run_ml_analysis_compat(examination_id: int, db: Session = Depends(get_db)):
    return predict(examination_id, db)
