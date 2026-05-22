from datetime import datetime
from typing import Any

from pydantic import BaseModel


class ExaminationListItem(BaseModel):
    id: int
    patient_full_name: str | None
    patient_age: int | None
    profession: str | None
    harmful_factors: str | None
    data_status: str
    ml_status: str
    decision_status: str
    created_at: datetime


class HistoryItem(BaseModel):
    id: int
    action: str
    entity_type: str
    entity_id: int
    old_value: Any | None = None
    new_value: Any | None = None
    user_display_name: str | None
    comment: str | None
    created_at: datetime
