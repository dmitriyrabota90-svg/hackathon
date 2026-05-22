from pydantic import BaseModel


class PredictedArticleRead(BaseModel):
    article_code: str
    article_title: str
    probability: float
    confidence: str
    evidence: list[str]


class MLPredictionRead(BaseModel):
    prediction_id: int
    examination_id: int
    model_version: str
    status: str
    warnings: list[str]
    articles: list[PredictedArticleRead]
