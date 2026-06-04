from sqlalchemy import Column, String, Integer, Float, Boolean, Text, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.models.base import BaseModel


class RiskAnalysis(BaseModel):
    __tablename__ = "risk_analyses"

    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id", ondelete="SET NULL"))
    compare_task_id = Column(UUID(as_uuid=True), ForeignKey("compare_tasks.id", ondelete="SET NULL"))
    name = Column(String(255), nullable=False)
    source_file_id = Column(UUID(as_uuid=True), ForeignKey("uploaded_files.id"))
    target_file_id = Column(UUID(as_uuid=True), ForeignKey("uploaded_files.id"))
    source_lang = Column(String(10), nullable=False)
    target_lang = Column(String(10), nullable=False)
    status = Column(String(20), default="pending")
    risk_score = Column(Float)
    risk_level = Column(String(20))
    findings_count = Column(Integer, default=0)
    error_message = Column(Text)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    findings = relationship("RiskFinding", back_populates="analysis", lazy="selectin", cascade="all, delete-orphan")


class RiskFinding(BaseModel):
    __tablename__ = "risk_findings"

    analysis_id = Column(UUID(as_uuid=True), ForeignKey("risk_analyses.id", ondelete="CASCADE"), nullable=False)
    rule_id = Column(UUID(as_uuid=True), ForeignKey("risk_rules.id"))
    category = Column(String(50), nullable=False)
    severity = Column(String(20), nullable=False)
    source_text = Column(Text, nullable=False)
    target_text = Column(Text, nullable=False)
    description = Column(Text)
    legal_impact = Column(Text)
    suggestion = Column(Text)
    confidence = Column(Float, default=0.8)
    status = Column(String(20), default="open")
    reviewed_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    reviewed_at = Column(DateTime)
    review_note = Column(Text)

    analysis = relationship("RiskAnalysis", back_populates="findings")


class RiskRule(BaseModel):
    __tablename__ = "risk_rules"

    name = Column(String(200), nullable=False)
    code = Column(String(50), unique=True, nullable=False)
    category = Column(String(50), nullable=False)
    description = Column(Text)
    pattern = Column(Text)
    severity = Column(String(20), default="medium")
    is_active = Column(Boolean, default=True)
    is_system = Column(Boolean, default=True)
    org_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id"))
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
