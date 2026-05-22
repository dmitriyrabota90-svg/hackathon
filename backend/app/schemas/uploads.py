from datetime import datetime
from typing import Any

from pydantic import BaseModel


class ManualFieldsRequest(BaseModel):
    fields: dict[str, Any]
    user_display_name: str | None = "MVP user"
    comment: str | None = None


class UploadResponse(BaseModel):
    upload_id: int
    parse_status: str
    warnings: list[str]
    extracted_data_ids: list[int]


class UploadedFileRead(BaseModel):
    id: int
    original_filename: str
    file_type: str
    parse_status: str
    warnings: list[str]
    raw_text: str | None = None
    raw_data: dict[str, Any] | None = None
    created_at: datetime


class ExtractedDataRead(BaseModel):
    id: int
    upload_id: int
    examination_id: int | None
    extracted_fields: dict[str, Any]
    missing_required_fields: list[str]
    low_confidence_fields: list[str]
    warnings: list[str]
    is_complete: bool
    created_at: datetime
