from sqlalchemy import Column, String, Integer, Float, Boolean, Text, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.models.base import BaseModel


class TranslationTask(BaseModel):
    __tablename__ = "translation_tasks"

    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id", ondelete="SET NULL"))
    name = Column(String(255), nullable=False)
    source_lang = Column(String(10), nullable=False)
    target_lang = Column(String(10), nullable=False)
    source_file_id = Column(UUID(as_uuid=True), ForeignKey("uploaded_files.id"))
    source_text = Column(Text)
    source_format = Column(String(10))
    status = Column(String(20), default="pending")
    word_count = Column(Integer, default=0)
    segment_count = Column(Integer, default=0)
    translated_count = Column(Integer, default=0)
    engine_type = Column(String(20), default="llm")
    terminology_base_id = Column(UUID(as_uuid=True))
    use_tm = Column(Boolean, default=True)
    options = Column(JSONB, default=dict)
    translator_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    reviewer_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    error_message = Column(Text)
    progress = Column(Float, default=0)
    confidence_score = Column(Float)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    segments = relationship("TranslationSegment", back_populates="task", lazy="selectin", cascade="all, delete-orphan")


class TranslationSegment(BaseModel):
    __tablename__ = "translation_segments"

    task_id = Column(UUID(as_uuid=True), ForeignKey("translation_tasks.id", ondelete="CASCADE"), nullable=False)
    segment_index = Column(Integer, nullable=False)
    source_text = Column(Text, nullable=False)
    translated_text = Column(Text)
    status = Column(String(20), default="pending")
    confidence_score = Column(Float)
    term_matches = Column(JSONB, default=list)
    tm_match = Column(Boolean, default=False)
    tm_source = Column(Text)
    translator_notes = Column(Text)
    reviewer_notes = Column(Text)
    reviewed_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    reviewed_at = Column(DateTime)

    task = relationship("TranslationTask", back_populates="segments")


class TranslationMemory(BaseModel):
    __tablename__ = "translation_memories"

    source_lang = Column(String(10), nullable=False)
    target_lang = Column(String(10), nullable=False)
    source_hash = Column(String(64), nullable=False, index=True)
    source_text = Column(Text, nullable=False)
    target_text = Column(Text, nullable=False)
    domain = Column(String(50))
    quality_score = Column(Float)
    usage_count = Column(Integer, default=1)
    org_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id"))
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
