from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import relationship

from backend.app.db.session import Base


class MLFeatureSet(Base):
    __tablename__ = "ml_feature_sets"

    id = Column(Integer, primary_key=True, index=True)
    examination_id = Column(Integer, ForeignKey("examinations.id"), nullable=False, index=True)
    features_json = Column(Text, nullable=False)
    is_complete = Column(Boolean, default=False, nullable=False)
    missing_required_fields_json = Column(Text, nullable=False)
    low_confidence_fields_json = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    examination = relationship("Examination", back_populates="feature_sets")


class MLPrediction(Base):
    __tablename__ = "ml_predictions"

    id = Column(Integer, primary_key=True, index=True)
    examination_id = Column(Integer, ForeignKey("examinations.id"), nullable=False, index=True)
    model_version = Column(String(128), nullable=False)
    status = Column(String(64), default="draft", nullable=False)
    warnings_json = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    examination = relationship("Examination", back_populates="predictions")
    articles = relationship("MLPredictedArticle", back_populates="prediction")
    decisions = relationship("DoctorDecision", back_populates="prediction")


class MLPredictedArticle(Base):
    __tablename__ = "ml_predicted_articles"

    id = Column(Integer, primary_key=True, index=True)
    prediction_id = Column(Integer, ForeignKey("ml_predictions.id"), nullable=False, index=True)
    article_code = Column(String(64), nullable=False)
    article_title = Column(String(255), nullable=False)
    probability = Column(Float, nullable=False)
    confidence = Column(String(32), nullable=False)
    evidence_json = Column(Text, nullable=False)

    prediction = relationship("MLPrediction", back_populates="articles")


class DoctorDecision(Base):
    __tablename__ = "doctor_decisions"

    id = Column(Integer, primary_key=True, index=True)
    prediction_id = Column(Integer, ForeignKey("ml_predictions.id"), nullable=False, index=True)
    examination_id = Column(Integer, ForeignKey("examinations.id"), nullable=False, index=True)
    final_status = Column(String(64), nullable=False)
    doctor_comment = Column(Text, nullable=True)
    correction_reason = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    prediction = relationship("MLPrediction", back_populates="decisions")
    examination = relationship("Examination", back_populates="decisions")
    articles = relationship("DoctorDecisionArticle", back_populates="decision")


class DoctorDecisionArticle(Base):
    __tablename__ = "doctor_decision_articles"

    id = Column(Integer, primary_key=True, index=True)
    decision_id = Column(Integer, ForeignKey("doctor_decisions.id"), nullable=False, index=True)
    article_code = Column(String(64), nullable=False)
    article_title = Column(String(255), nullable=False)
    source = Column(String(64), nullable=False)
    comment = Column(Text, nullable=True)

    decision = relationship("DoctorDecision", back_populates="articles")
