from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import relationship

from backend.app.db.session import Base


class UploadedFile(Base):
    __tablename__ = "uploaded_files"

    id = Column(Integer, primary_key=True, index=True)
    original_filename = Column(String(255), nullable=False)
    file_type = Column(String(16), nullable=False)
    storage_path = Column(String(512), nullable=False)
    parse_status = Column(String(64), default="uploaded", nullable=False)
    raw_text = Column(Text, nullable=True)
    raw_data_json = Column(Text, nullable=True)
    warnings_json = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    extracted_data = relationship("ExtractedData", back_populates="upload", uselist=False)


class ExtractedData(Base):
    __tablename__ = "extracted_data"

    id = Column(Integer, primary_key=True, index=True)
    upload_id = Column(Integer, ForeignKey("uploaded_files.id"), nullable=False, index=True)
    examination_id = Column(Integer, ForeignKey("examinations.id"), nullable=True, index=True)
    extracted_fields_json = Column(Text, nullable=False)
    missing_required_fields_json = Column(Text, nullable=False)
    low_confidence_fields_json = Column(Text, nullable=False)
    warnings_json = Column(Text, nullable=False)
    is_complete = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    upload = relationship("UploadedFile", back_populates="extracted_data")
    examination = relationship("Examination", back_populates="extracted_data")
