from sqlalchemy.orm import Session

from backend.app.models.ml import DoctorDecision, DoctorDecisionArticle, MLPrediction
from backend.app.schemas.decisions import DoctorDecisionCreate
from backend.app.services.audit_service import write_audit_log


def create_doctor_decision(db: Session, payload: DoctorDecisionCreate) -> DoctorDecision | None:
    prediction = db.get(MLPrediction, payload.prediction_id)
    if prediction is None:
        return None

    previous_decision = (
        db.query(DoctorDecision)
        .filter(DoctorDecision.examination_id == payload.examination_id)
        .order_by(DoctorDecision.id.desc())
        .first()
    )
    decision = DoctorDecision(
        prediction_id=payload.prediction_id,
        examination_id=payload.examination_id,
        final_status=payload.final_status,
        doctor_comment=payload.doctor_comment,
        correction_reason=payload.correction_reason,
    )
    db.add(decision)
    db.flush()

    selected_codes = {item.article_code for item in payload.selected_articles}
    for item in payload.selected_articles:
        db.add(
            DoctorDecisionArticle(
                decision_id=decision.id,
                article_code=item.article_code,
                article_title=item.article_title,
                source="model_confirmed",
                comment=item.comment,
            )
        )

    for article in prediction.articles:
        if article.article_code not in selected_codes:
            db.add(
                DoctorDecisionArticle(
                    decision_id=decision.id,
                    article_code=article.article_code,
                    article_title=article.article_title,
                    source="model_removed",
                    comment="Врач удалил статью модели",
                )
            )

    for item in payload.added_manual_articles:
        db.add(
            DoctorDecisionArticle(
                decision_id=decision.id,
                article_code=item.article_code,
                article_title=item.article_title,
                source="doctor_added",
                comment=item.comment,
            )
        )

    db.commit()
    db.refresh(decision)
    user = payload.user_display_name or "Профпатолог"
    write_audit_log(
        db,
        entity_type="DoctorDecision",
        entity_id=decision.id,
        action="doctor_decision_created",
        old_value={"final_status": previous_decision.final_status} if previous_decision else None,
        new_value={
            "final_status": decision.final_status,
            "correction_reason": decision.correction_reason,
            "articles": [{"code": article.article_code, "source": article.source} for article in decision.articles],
        },
        user_display_name=user,
        comment=payload.doctor_comment,
    )
    if previous_decision is None or previous_decision.final_status != decision.final_status:
        write_audit_log(
            db,
            entity_type="DoctorDecision",
            entity_id=decision.id,
            action="doctor_status_changed",
            old_value={"final_status": previous_decision.final_status} if previous_decision else None,
            new_value={"final_status": decision.final_status},
            user_display_name=user,
            comment=payload.correction_reason,
        )
    for article in decision.articles:
        if article.source == "doctor_added":
            write_audit_log(
                db,
                entity_type="DoctorDecisionArticle",
                entity_id=article.id,
                action="doctor_article_added",
                new_value={"article_code": article.article_code, "article_title": article.article_title},
                user_display_name=user,
            )
        if article.source == "model_removed":
            write_audit_log(
                db,
                entity_type="DoctorDecisionArticle",
                entity_id=article.id,
                action="doctor_article_removed",
                old_value={"article_code": article.article_code, "article_title": article.article_title},
                user_display_name=user,
            )
    return decision
