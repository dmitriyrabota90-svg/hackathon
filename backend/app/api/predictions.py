from fastapi import APIRouter, HTTPException

from backend.app.db.session import SessionLocal
from backend.app.ml.model_service import get_prediction_payload


router = APIRouter(prefix="/predictions", tags=["predictions"])


@router.get("/{prediction_id}")
def get_prediction(prediction_id: int):
    with SessionLocal() as db:
        payload = get_prediction_payload(db, prediction_id)
    if payload is None:
        raise HTTPException(status_code=404, detail="Prediction not found.")
    return payload
