from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from backend.app.core.config import get_settings
from backend.app.db.session import get_db
from backend.app.models.upload import ExtractedData, UploadedFile
from backend.app.schemas.uploads import ExtractedDataRead, ManualFieldsRequest, UploadedFileRead, UploadResponse
from backend.app.services.json_utils import loads
from backend.app.services.upload_service import apply_manual_fields, handle_csv_upload, handle_pdf_upload


router = APIRouter(prefix="/uploads", tags=["uploads"])


def _upload_response(upload: UploadedFile, extracted: list[ExtractedData]) -> UploadResponse:
    return UploadResponse(
        upload_id=upload.id,
        parse_status=upload.parse_status,
        warnings=loads(upload.warnings_json, []),
        extracted_data_ids=[item.id for item in extracted],
    )


def _extracted_read(item: ExtractedData) -> ExtractedDataRead:
    return ExtractedDataRead(
        id=item.id,
        upload_id=item.upload_id,
        examination_id=item.examination_id,
        extracted_fields=loads(item.extracted_fields_json, {}),
        missing_required_fields=loads(item.missing_required_fields_json, []),
        low_confidence_fields=loads(item.low_confidence_fields_json, []),
        warnings=loads(item.warnings_json, []),
        is_complete=item.is_complete,
        created_at=item.created_at,
    )


@router.post("/csv", response_model=UploadResponse)
def upload_csv(file: UploadFile = File(...), db: Session = Depends(get_db)) -> UploadResponse:
    if not (file.filename or "").lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only .csv files are accepted.")
    settings = get_settings()
    upload, extracted = handle_csv_upload(db, file, settings.upload_dir)
    return _upload_response(upload, extracted)


@router.post("/pdf", response_model=UploadResponse)
def upload_pdf(file: UploadFile = File(...), db: Session = Depends(get_db)) -> UploadResponse:
    if not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only .pdf files are accepted.")
    settings = get_settings()
    upload, extracted = handle_pdf_upload(db, file, settings.upload_dir)
    return _upload_response(upload, extracted)


@router.get("/{upload_id}", response_model=UploadedFileRead)
def get_upload(upload_id: int, db: Session = Depends(get_db)) -> UploadedFileRead:
    upload = db.get(UploadedFile, upload_id)
    if upload is None:
        raise HTTPException(status_code=404, detail="Upload not found.")
    return UploadedFileRead(
        id=upload.id,
        original_filename=upload.original_filename,
        file_type=upload.file_type,
        parse_status=upload.parse_status,
        warnings=loads(upload.warnings_json, []),
        raw_text=upload.raw_text,
        raw_data=loads(upload.raw_data_json, {}),
        created_at=upload.created_at,
    )


@router.get("/{upload_id}/extracted-data", response_model=list[ExtractedDataRead])
def get_extracted_data(upload_id: int, db: Session = Depends(get_db)) -> list[ExtractedDataRead]:
    items = db.query(ExtractedData).filter(ExtractedData.upload_id == upload_id).order_by(ExtractedData.id.asc()).all()
    if not items:
        upload = db.get(UploadedFile, upload_id)
        if upload is None:
            raise HTTPException(status_code=404, detail="Upload not found.")
    return [_extracted_read(item) for item in items]


@router.post("/{upload_id}/manual-fields", response_model=ExtractedDataRead)
def update_manual_fields(
    upload_id: int,
    payload: ManualFieldsRequest,
    db: Session = Depends(get_db),
) -> ExtractedDataRead:
    item = apply_manual_fields(
        db,
        upload_id=upload_id,
        fields=payload.fields,
        user_display_name=payload.user_display_name,
        comment=payload.comment,
    )
    if item is None:
        raise HTTPException(status_code=404, detail="Extracted data not found for upload.")
    return _extracted_read(item)
