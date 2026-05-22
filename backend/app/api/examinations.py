from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.db.session import get_db
from backend.app.models.clinical import Examination
from backend.app.schemas.examinations import ExaminationListItem


router = APIRouter(prefix="/examinations", tags=["examinations"])


@router.get("", response_model=list[ExaminationListItem])
def list_examinations(db: Session = Depends(get_db)) -> list[ExaminationListItem]:
    examinations = db.query(Examination).order_by(Examination.created_at.desc()).limit(100).all()
    rows: list[ExaminationListItem] = []
    for exam in examinations:
        extracted = exam.extracted_data[-1] if exam.extracted_data else None
        prediction = exam.predictions[-1] if exam.predictions else None
        decision = exam.decisions[-1] if exam.decisions else None
        rows.append(
            ExaminationListItem(
                id=exam.id,
                patient_full_name=exam.patient.full_name if exam.patient else None,
                patient_age=exam.patient.age if exam.patient else None,
                profession=exam.profession,
                harmful_factors=exam.harmful_factors,
                data_status="complete" if extracted and extracted.is_complete else "requires_manual_input",
                ml_status=prediction.status if prediction else "not_started",
                decision_status=decision.final_status if decision else "not_saved",
                created_at=exam.created_at,
            )
        )
    return rows
