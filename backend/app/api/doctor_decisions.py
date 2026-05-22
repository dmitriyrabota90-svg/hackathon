from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Session

from backend.app.db.session import get_db
from backend.app.models.audit import AuditLog
from backend.app.models.ml import DoctorDecision
from backend.app.models.upload import ExtractedData
from backend.app.schemas.decisions import DoctorDecisionCreate, DoctorDecisionRead
from backend.app.schemas.examinations import HistoryItem
from backend.app.services.decision_service import create_doctor_decision
from backend.app.services.json_utils import loads


router = APIRouter(tags=["doctor-decisions"])


def _decision_read(decision: DoctorDecision) -> DoctorDecisionRead:
    def by_source(source: str):
        return [
            {
                "article_code": article.article_code,
                "article_title": article.article_title,
                "source": article.source,
                "comment": article.comment,
            }
            for article in decision.articles
            if article.source == source
        ]

    return DoctorDecisionRead(
        id=decision.id,
        prediction_id=decision.prediction_id,
        examination_id=decision.examination_id,
        final_status=decision.final_status,
        selected_articles=by_source("model_confirmed"),
        removed_model_articles=by_source("model_removed"),
        added_manual_articles=by_source("doctor_added"),
        doctor_comment=decision.doctor_comment,
        correction_reason=decision.correction_reason,
        created_at=decision.created_at,
    )


@router.post("/doctor-decisions", response_model=DoctorDecisionRead)
def create_decision(payload: DoctorDecisionCreate, db: Session = Depends(get_db)) -> DoctorDecisionRead:
    decision = create_doctor_decision(db, payload)
    if decision is None:
        raise HTTPException(status_code=404, detail="Prediction not found.")
    return _decision_read(decision)


@router.get("/examinations/{examination_id}/decision", response_model=DoctorDecisionRead | None)
def get_examination_decision(examination_id: int, db: Session = Depends(get_db)):
    decision = (
        db.query(DoctorDecision)
        .filter(DoctorDecision.examination_id == examination_id)
        .order_by(DoctorDecision.id.desc())
        .first()
    )
    return _decision_read(decision) if decision else None


@router.get("/examinations/{examination_id}/history", response_model=list[HistoryItem])
def get_examination_history(examination_id: int, db: Session = Depends(get_db)) -> list[HistoryItem]:
    upload_ids = [
        int(item.upload_id)
        for item in db.query(ExtractedData).filter(ExtractedData.examination_id == examination_id).all()
    ]
    decisions = db.query(DoctorDecision).filter(DoctorDecision.examination_id == examination_id).all()
    decision_ids = [int(item.id) for item in decisions]
    decision_article_ids = [int(article.id) for decision in decisions for article in decision.articles]
    prediction_ids = [int(prediction.id) for decision in decisions for prediction in [decision.prediction] if prediction]
    clauses = [(AuditLog.entity_type == "Examination") & (AuditLog.entity_id == examination_id)]
    if upload_ids:
        clauses.append((AuditLog.entity_type == "UploadedFile") & (AuditLog.entity_id.in_(upload_ids)))
    if prediction_ids:
        clauses.append((AuditLog.entity_type == "MLPrediction") & (AuditLog.entity_id.in_(prediction_ids)))
    if decision_ids:
        clauses.append((AuditLog.entity_type == "DoctorDecision") & (AuditLog.entity_id.in_(decision_ids)))
    if decision_article_ids:
        clauses.append((AuditLog.entity_type == "DoctorDecisionArticle") & (AuditLog.entity_id.in_(decision_article_ids)))

    logs = db.query(AuditLog).filter(or_(*clauses)).order_by(AuditLog.created_at.desc()).limit(100).all()
    return (
        [
            HistoryItem(
                id=log.id,
                action=log.action,
                entity_type=log.entity_type,
                entity_id=log.entity_id,
                old_value=loads(log.old_value_json, None),
                new_value=loads(log.new_value_json, None),
                user_display_name=log.user_display_name,
                comment=log.comment,
                created_at=log.created_at,
            )
            for log in logs
        ]
    )
