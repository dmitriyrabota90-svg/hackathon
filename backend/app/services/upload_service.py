from datetime import date
from pathlib import Path
from typing import Any

from fastapi import UploadFile
from sqlalchemy.orm import Session

from backend.app.models.clinical import Examination, Patient
from backend.app.models.upload import ExtractedData, UploadedFile
from backend.app.parsers.csv_parser import parse_csv_file
from backend.app.parsers.pdf_parser import PDFParserService
from backend.app.services.audit_service import write_audit_log
from backend.app.services.json_utils import dumps, loads
from backend.app.validators.feature_validator import validate_ml_features


PATIENT_FIELDS = {"full_name", "birth_date", "age", "sex", "snils"}
EXAM_FIELDS = {"profession", "organization", "department", "work_experience_years", "harmful_factors"}


def _save_upload_file(upload_file: UploadFile, target_dir: Path) -> Path:
    target_dir.mkdir(parents=True, exist_ok=True)
    safe_name = Path(upload_file.filename or "upload.bin").name
    target = target_dir / safe_name
    index = 1
    while target.exists():
        target = target_dir / f"{target.stem}_{index}{target.suffix}"
        index += 1
    with target.open("wb") as f:
        f.write(upload_file.file.read())
    return target


def _patient_payload(fields: dict[str, Any]) -> dict[str, Any]:
    payload = {key: fields.get(key) for key in PATIENT_FIELDS if key in fields}
    birth_date = payload.get("birth_date")
    if isinstance(birth_date, str) and birth_date.strip():
        try:
            payload["birth_date"] = date.fromisoformat(birth_date.strip())
        except ValueError:
            payload.pop("birth_date", None)
    return payload


def _exam_payload(fields: dict[str, Any]) -> dict[str, Any]:
    payload = {key: fields.get(key) for key in EXAM_FIELDS if key in fields}
    factors = payload.get("harmful_factors")
    if isinstance(factors, list):
        payload["harmful_factors"] = "; ".join(str(item) for item in factors)
    return payload


def _create_patient_and_exam(db: Session, fields: dict[str, Any]) -> Examination:
    patient = Patient(**_patient_payload(fields))
    db.add(patient)
    db.flush()
    exam = Examination(patient_id=patient.id, **_exam_payload(fields))
    db.add(exam)
    db.flush()
    return exam


def _create_extracted_data(
    db: Session,
    *,
    upload: UploadedFile,
    fields: dict[str, Any],
    warnings: list[str],
    low_confidence: list[str] | None = None,
) -> ExtractedData:
    validation = validate_ml_features(fields)
    merged_warnings = list(dict.fromkeys(warnings + validation["warnings"]))
    low_confidence_fields = list(dict.fromkeys((low_confidence or []) + validation["low_confidence_fields"]))
    exam = _create_patient_and_exam(db, validation["extracted_fields"])
    exam.status = "ready_for_ml" if validation["is_complete"] else "requires_manual_input"
    item = ExtractedData(
        upload_id=upload.id,
        examination_id=exam.id,
        extracted_fields_json=dumps(validation["extracted_fields"]),
        missing_required_fields_json=dumps(validation["missing_required_fields"]),
        low_confidence_fields_json=dumps(low_confidence_fields),
        warnings_json=dumps(merged_warnings),
        is_complete=validation["is_complete"],
    )
    db.add(item)
    db.flush()
    return item


def handle_csv_upload(db: Session, upload_file: UploadFile, upload_dir: Path) -> tuple[UploadedFile, list[ExtractedData]]:
    path = _save_upload_file(upload_file, upload_dir)
    parsed = parse_csv_file(path)
    upload = UploadedFile(
        original_filename=upload_file.filename or path.name,
        file_type="csv",
        storage_path=str(path),
        parse_status="parsing",
        raw_data_json=dumps(parsed),
        warnings_json=dumps(parsed["warnings"]),
    )
    db.add(upload)
    db.flush()

    extracted_items = [
        _create_extracted_data(db, upload=upload, fields=record["fields"], warnings=parsed["warnings"])
        for record in parsed["records"]
    ]
    if not extracted_items:
        upload.parse_status = "failed"
    elif any(not item.is_complete for item in extracted_items):
        upload.parse_status = "requires_manual_input"
    elif parsed["warnings"]:
        upload.parse_status = "parsed_with_warnings"
    else:
        upload.parse_status = "parsed"
    upload.warnings_json = dumps(parsed["warnings"])
    db.commit()
    db.refresh(upload)
    write_audit_log(
        db,
        entity_type="UploadedFile",
        entity_id=upload.id,
        action="upload_file",
        new_value={"file_type": "csv", "parse_status": upload.parse_status},
        user_display_name="Профпатолог",
        comment="CSV upload",
    )
    write_audit_log(
        db,
        entity_type="UploadedFile",
        entity_id=upload.id,
        action="parse_csv",
        new_value={"row_count": parsed["row_count"], "warnings": parsed["warnings"]},
        user_display_name="Профпатолог",
        comment="CSV parsed",
    )
    for item in extracted_items:
        write_audit_log(
            db,
            entity_type="Examination",
            entity_id=int(item.examination_id or 0),
            action="feature_validation_passed" if item.is_complete else "feature_validation_failed",
            new_value={
                "missing_required_fields": loads(item.missing_required_fields_json, []),
                "low_confidence_fields": loads(item.low_confidence_fields_json, []),
            },
            user_display_name="Профпатолог",
            comment="Проверка полноты признаков после CSV",
        )
    if upload.parse_status == "failed":
        write_audit_log(
            db,
            entity_type="UploadedFile",
            entity_id=upload.id,
            action="parse_failed",
            new_value={"warnings": parsed["warnings"]},
            user_display_name="Профпатолог",
            comment="CSV parsing failed",
        )
    return upload, extracted_items


def handle_pdf_upload(db: Session, upload_file: UploadFile, upload_dir: Path) -> tuple[UploadedFile, list[ExtractedData]]:
    path = _save_upload_file(upload_file, upload_dir)
    parsed = PDFParserService().parse(path)
    upload = UploadedFile(
        original_filename=upload_file.filename or path.name,
        file_type="pdf",
        storage_path=str(path),
        parse_status=parsed.parse_status,
        raw_text=parsed.raw_text,
        raw_data_json=dumps({"extracted_fields": parsed.extracted_fields}),
        warnings_json=dumps(parsed.warnings),
    )
    db.add(upload)
    db.flush()
    extracted_items: list[ExtractedData] = []
    if parsed.parse_status != "requires_ocr":
        extracted_items.append(
            _create_extracted_data(
                db,
                upload=upload,
                fields=parsed.extracted_fields,
                warnings=parsed.warnings,
                low_confidence=parsed.low_confidence_fields,
            )
        )
        if extracted_items and not extracted_items[0].is_complete:
            upload.parse_status = "requires_manual_input"
    db.commit()
    db.refresh(upload)
    write_audit_log(
        db,
        entity_type="UploadedFile",
        entity_id=upload.id,
        action="upload_file",
        new_value={"file_type": "pdf", "parse_status": upload.parse_status},
        user_display_name="Профпатолог",
        comment="PDF upload",
    )
    write_audit_log(
        db,
        entity_type="UploadedFile",
        entity_id=upload.id,
        action="parse_pdf",
        new_value={"parse_status": upload.parse_status, "warnings": parsed.warnings},
        user_display_name="Профпатолог",
        comment="PDF parsed",
    )
    if upload.parse_status == "requires_ocr":
        write_audit_log(
            db,
            entity_type="UploadedFile",
            entity_id=upload.id,
            action="requires_ocr",
            new_value={"warnings": parsed.warnings},
            user_display_name="Профпатолог",
            comment="PDF parsing requires manual review",
        )
    if upload.parse_status == "failed":
        write_audit_log(
            db,
            entity_type="UploadedFile",
            entity_id=upload.id,
            action="parse_failed",
            new_value={"warnings": parsed.warnings},
            user_display_name="Профпатолог",
            comment="PDF parsing failed",
        )
    return upload, extracted_items


def apply_manual_fields(
    db: Session,
    *,
    upload_id: int,
    fields: dict[str, Any],
    user_display_name: str | None,
    comment: str | None,
) -> ExtractedData | None:
    extracted = (
        db.query(ExtractedData)
        .filter(ExtractedData.upload_id == upload_id)
        .order_by(ExtractedData.id.asc())
        .first()
    )
    if extracted is None:
        return None

    old_fields = loads(extracted.extracted_fields_json, {})
    merged = {**old_fields, **fields}
    validation = validate_ml_features(merged)
    extracted.extracted_fields_json = dumps(validation["extracted_fields"])
    extracted.missing_required_fields_json = dumps(validation["missing_required_fields"])
    extracted.low_confidence_fields_json = dumps(validation["low_confidence_fields"])
    extracted.warnings_json = dumps(validation["warnings"])
    extracted.is_complete = validation["is_complete"]

    if extracted.examination is not None:
        exam = extracted.examination
        patient = exam.patient
        patient_updates = _patient_payload(validation["extracted_fields"])
        exam_updates = _exam_payload(validation["extracted_fields"])
        if patient is not None:
            for key, value in patient_updates.items():
                setattr(patient, key, value)
        for key, value in exam_updates.items():
            setattr(exam, key, value)
        exam.status = "ready_for_ml" if validation["is_complete"] else "requires_manual_input"

    upload = db.get(UploadedFile, upload_id)
    if upload:
        upload.parse_status = "parsed" if extracted.is_complete else "requires_manual_input"
        upload.warnings_json = dumps(validation["warnings"])

    db.commit()
    db.refresh(extracted)
    write_audit_log(
        db,
        entity_type="UploadedFile",
        entity_id=upload_id,
        action="manual_field_update",
        old_value=old_fields,
        new_value=validation["extracted_fields"],
        user_display_name=user_display_name or "Профпатолог",
        comment=comment,
    )
    write_audit_log(
        db,
        entity_type="Examination",
        entity_id=int(extracted.examination_id or 0),
        action="feature_validation_passed" if extracted.is_complete else "feature_validation_failed",
        new_value={
            "missing_required_fields": validation["missing_required_fields"],
            "low_confidence_fields": validation["low_confidence_fields"],
        },
        user_display_name=user_display_name or "Профпатолог",
        comment="Проверка полноты признаков после ручного ввода",
    )
    return extracted
