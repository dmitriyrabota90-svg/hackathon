from typing import Any

from sqlalchemy.orm import Session

from backend.app.ml.feature_builder import build_features_for_examination
from backend.app.ml.model_registry import get_active_model
from backend.app.models.clinical import Examination
from backend.app.models.ml import MLFeatureSet, MLPredictedArticle, MLPrediction
from backend.app.services.audit_service import write_audit_log
from backend.app.services.json_utils import dumps, loads
from backend.app.validators.feature_validator import validate_ml_features


def _prediction_payload(prediction: MLPrediction) -> dict[str, Any]:
    return {
        "prediction_id": prediction.id,
        "model_version": prediction.model_version,
        "status": prediction.status,
        "predicted_articles": [
            {
                "id": article.id,
                "article_code": article.article_code,
                "article_title": article.article_title,
                "probability": article.probability,
                "confidence": article.confidence,
                "evidence": loads(article.evidence_json, []),
            }
            for article in prediction.articles
        ],
        "warnings": loads(prediction.warnings_json, []),
    }


def get_prediction_payload(db: Session, prediction_id: int) -> dict[str, Any] | None:
    prediction = db.get(MLPrediction, prediction_id)
    if prediction is None:
        return None
    payload = _prediction_payload(prediction)
    examination = prediction.examination
    patient = examination.patient if examination else None
    payload["examination"] = {
        "id": examination.id,
        "profession": examination.profession,
        "organization": examination.organization,
        "department": examination.department,
        "work_experience_years": examination.work_experience_years,
        "harmful_factors": examination.harmful_factors,
        "status": examination.status,
    } if examination else None
    payload["patient"] = {
        "id": patient.id,
        "full_name": patient.full_name,
        "age": patient.age,
        "sex": patient.sex,
        "snils": patient.snils,
    } if patient else None
    return payload


def run_prediction(db: Session, examination_id: int) -> tuple[int, dict[str, Any]]:
    examination = db.get(Examination, examination_id)
    if examination is None:
        return 404, {"status": "not_found", "message": "Обследование не найдено"}

    features = build_features_for_examination(db, examination_id) or {}
    validation = validate_ml_features(features)
    if not validation["is_complete"]:
        write_audit_log(
            db,
            entity_type="Examination",
            entity_id=examination_id,
            action="feature_validation_failed",
            new_value={
                "missing_required_fields": validation["missing_required_fields"],
                "low_confidence_fields": validation["low_confidence_fields"],
            },
            user_display_name="Профпатолог",
            comment="Недостаточно данных для ML-модели",
        )
        return 409, {
            "status": "not_enough_data",
            "message": "Недостаточно данных для ML-модели",
            "missing_required_fields": validation["missing_required_fields"],
            "low_confidence_fields": validation["low_confidence_fields"],
            "warnings": validation["warnings"],
        }

    write_audit_log(
        db,
        entity_type="Examination",
        entity_id=examination_id,
        action="feature_validation_passed",
        new_value={"feature_count": len(validation["extracted_fields"])},
        user_display_name="Профпатолог",
        comment="Признаки достаточны для запуска ML-модели",
    )

    feature_set = MLFeatureSet(
        examination_id=examination_id,
        features_json=dumps(validation["extracted_fields"]),
        is_complete=True,
        missing_required_fields_json="[]",
        low_confidence_fields_json=dumps(validation["low_confidence_fields"]),
    )
    db.add(feature_set)

    model = get_active_model()
    write_audit_log(
        db,
        entity_type="Examination",
        entity_id=examination_id,
        action="ml_prediction_started",
        new_value={"model_version": model.MODEL_VERSION},
        user_display_name="Профпатолог",
        comment="Запуск ML-модели",
    )
    try:
        result = model.predict_articles(validation["extracted_fields"])
    except Exception as exc:
        write_audit_log(
            db,
            entity_type="Examination",
            entity_id=examination_id,
            action="ml_prediction_failed",
            new_value={"error": str(exc)},
            user_display_name="Профпатолог",
            comment="Ошибка ML-модели",
        )
        return 500, {"status": "ml_prediction_failed", "message": "Ошибка ML-модели", "warnings": [str(exc)]}

    prediction = MLPrediction(
        examination_id=examination_id,
        model_version=result["model_version"],
        status=result["status"],
        warnings_json=dumps(result["warnings"]),
    )
    db.add(prediction)
    db.flush()

    for article in result["articles"]:
        db.add(
            MLPredictedArticle(
                prediction_id=prediction.id,
                article_code=article["article_code"],
                article_title=article["article_title"],
                probability=float(article["probability"]),
                confidence=article["confidence"],
                evidence_json=dumps(article["evidence"]),
            )
        )

    db.commit()
    db.refresh(prediction)
    write_audit_log(
        db,
        entity_type="MLPrediction",
        entity_id=prediction.id,
        action="ml_prediction_completed",
        new_value=_prediction_payload(prediction),
        user_display_name="Профпатолог",
        comment="Результат ML-модели сохранён",
    )
    return 200, _prediction_payload(prediction)
