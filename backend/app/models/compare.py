from sqlalchemy import Column, String, Integer, Float, Boolean, Text, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.models.base import BaseModel


class CompareTask(BaseModel):
    __tablename__ = "compare_tasks"

    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id", ondelete="SET NULL"))
    name = Column(String(255), nullable=False)
    source_file_id = Column(UUID(as_uuid=True), ForeignKey("uploaded_files.id"))
    target_file_id = Column(UUID(as_uuid=True), ForeignKey("uploaded_files.id"))
    source_lang = Column(String(10), nullable=False)
    target_lang = Column(String(10), nullable=False)
    source_text = Column(Text)
    target_text = Column(Text)
    status = Column(String(20), default="pending")
    check_items = Column(JSONB, nullable=False, default=list)
    similarity_threshold = Column(Float, default=0.85)
    total_pairs = Column(Integer, default=0)
    matched_pairs = Column(Integer, default=0)
    issues_found = Column(Integer, default=0)
    issues_resolved = Column(Integer, default=0)
    error_message = Column(Text)
    progress = Column(Float, default=0)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    pairs = relationship("AlignmentPair", back_populates="task", lazy="selectin", cascade="all, delete-orphan")
    issues = relationship("CompareIssue", back_populates="task", lazy="selectin", cascade="all, delete-orphan")


class AlignmentPair(BaseModel):
    __tablename__ = "alignment_pairs"

    task_id = Column(UUID(as_uuid=True), ForeignKey("compare_tasks.id", ondelete="CASCADE"), nullable=False)
    pair_index = Column(Integer, nullable=False)
    source_segment = Column(Text, nullable=False)
    target_segment = Column(Text, nullable=False)
    source_position = Column(JSONB)
    target_position = Column(JSONB)
    similarity_score = Column(Float)
    alignment_type = Column(String(20), default="auto")
    is_reviewed = Column(Boolean, default=False)

    task = relationship("CompareTask", back_populates="pairs")


class CompareIssue(BaseModel):
    __tablename__ = "compare_issues"

    task_id = Column(UUID(as_uuid=True), ForeignKey("compare_tasks.id", ondelete="CASCADE"), nullable=False)
    pair_id = Column(UUID(as_uuid=True), ForeignKey("alignment_pairs.id", ondelete="CASCADE"))
    issue_type = Column(String(50), nullable=False)
    severity = Column(String(20), nullable=False)
    source_text = Column(Text, nullable=False)
    target_text = Column(Text, nullable=False)
    description = Column(Text)
    suggestion = Column(Text)
    position = Column(JSONB)
    status = Column(String(20), default="open")
    resolved_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    resolved_at = Column(DateTime)
    resolution_note = Column(Text)

    task = relationship("CompareTask", back_populates="issues")
