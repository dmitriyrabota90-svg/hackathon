from sqlalchemy import Column, Date, DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import relationship

from backend.app.db.session import Base


class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(255), nullable=True)
    birth_date = Column(Date, nullable=True)
    age = Column(Integer, nullable=True)
    sex = Column(String(32), nullable=True)
    snils = Column(String(64), nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    examinations = relationship("Examination", back_populates="patient")


class Examination(Base):
    __tablename__ = "examinations"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    profession = Column(String(255), nullable=True)
    organization = Column(String(255), nullable=True)
    department = Column(String(255), nullable=True)
    work_experience_years = Column(Float, nullable=True)
    harmful_factors = Column(Text, nullable=True)
    status = Column(String(64), default="draft", nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    patient = relationship("Patient", back_populates="examinations")
    extracted_data = relationship("ExtractedData", back_populates="examination")
    feature_sets = relationship("MLFeatureSet", back_populates="examination")
    predictions = relationship("MLPrediction", back_populates="examination")
    decisions = relationship("DoctorDecision", back_populates="examination")
