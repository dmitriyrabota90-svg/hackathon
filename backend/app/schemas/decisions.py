from datetime import datetime
from typing import Literal

from pydantic import BaseModel


FinalStatus = Literal["fit", "not_fit", "needs_additional_exam", "unclear"]
CorrectionReason = Literal[
    "model_wrong_article",
    "missing_data",
    "bad_pdf_recognition",
    "doctor_disagrees",
    "additional_exam_required",
    "other",
]


class DecisionArticleInput(BaseModel):
    article_code: str
    article_title: str
    comment: str | None = None


class DoctorDecisionCreate(BaseModel):
    prediction_id: int
    examination_id: int
    final_status: FinalStatus
    selected_articles: list[DecisionArticleInput] = []
    added_manual_articles: list[DecisionArticleInput] = []
    doctor_comment: str | None = None
    correction_reason: CorrectionReason | None = None
    user_display_name: str | None = "MVP doctor"


class DoctorDecisionArticleRead(BaseModel):
    article_code: str
    article_title: str
    source: str
    comment: str | None


class DoctorDecisionRead(BaseModel):
    id: int
    prediction_id: int
    examination_id: int
    final_status: str
    selected_articles: list[DoctorDecisionArticleRead]
    removed_model_articles: list[DoctorDecisionArticleRead]
    added_manual_articles: list[DoctorDecisionArticleRead]
    doctor_comment: str | None
    correction_reason: str | None
    created_at: datetime
