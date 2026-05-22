from typing import Any

from sqlalchemy.orm import Session

from backend.app.models.clinical import Examination
from backend.app.models.upload import ExtractedData
from backend.app.services.json_utils import loads


def _split_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    return [part.strip() for part in str(value).replace(",", ";").split(";") if part.strip()]


def build_features_for_examination(db: Session, examination_id: int) -> dict[str, Any] | None:
    examination = db.get(Examination, examination_id)
    if examination is None:
        return None

    patient = examination.patient
    extracted = (
        db.query(ExtractedData)
        .filter(ExtractedData.examination_id == examination_id)
        .order_by(ExtractedData.id.desc())
        .first()
    )
    fields = loads(extracted.extracted_fields_json, {}) if extracted else {}

    merged: dict[str, Any] = dict(fields)
    if patient is not None:
        merged.update(
            {
                "full_name": merged.get("full_name") or patient.full_name,
                "birth_date": merged.get("birth_date") or patient.birth_date,
                "age": merged.get("age") or patient.age,
                "sex": merged.get("sex") or patient.sex,
                "snils": merged.get("snils") or patient.snils,
            }
        )
    merged.update(
        {
            "profession": merged.get("profession") or examination.profession,
            "organization": merged.get("organization") or examination.organization,
            "department": merged.get("department") or examination.department,
            "work_experience_years": merged.get("work_experience_years") or examination.work_experience_years,
            "harmful_factors": _split_list(merged.get("harmful_factors") or examination.harmful_factors),
        }
    )
    return merged
