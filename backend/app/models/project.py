from sqlalchemy import Column, String, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.models.base import BaseModel


class Project(BaseModel):
    __tablename__ = "projects"

    name = Column(String(255), nullable=False)
    description = Column(String)
    owner_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    org_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id"))
    source_lang = Column(String(10), nullable=False)
    target_lang = Column(String(10), nullable=False)
    status = Column(String(20), default="active")
    deadline = Column(DateTime)
    terminology_base_ids = Column(JSONB, default=list)
    workflow_id = Column(UUID(as_uuid=True))
    metadata = Column(JSONB, default=dict)

    members = relationship("ProjectMember", back_populates="project", lazy="selectin", cascade="all, delete-orphan")


class ProjectMember(BaseModel):
    __tablename__ = "project_members"
    __table_args__ = (UniqueConstraint("project_id", "user_id"),)

    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    role = Column(String(20), nullable=False)
    joined_at = Column(DateTime)

    project = relationship("Project", back_populates="members")


class Workflow(BaseModel):
    __tablename__ = "workflows"

    name = Column(String(200), nullable=False)
    description = Column(String)
    org_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id"))
    steps = Column(JSONB, nullable=False, default=list)
    is_active = Column(Boolean, default=True)
    is_system = Column(Boolean, default=False)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))


class WorkflowInstance(BaseModel):
    __tablename__ = "workflow_instances"

    workflow_id = Column(UUID(as_uuid=True), ForeignKey("workflows.id"), nullable=False)
    target_type = Column(String(50), nullable=False)
    target_id = Column(UUID(as_uuid=True), nullable=False)
    current_step = Column(String, default=0)
    total_steps = Column(String, default=0)
    status = Column(String(20), default="active")
    assigned_to = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    started_at = Column(DateTime)
    completed_at = Column(DateTime)


class WorkflowLog(BaseModel):
    __tablename__ = "workflow_logs"

    instance_id = Column(UUID(as_uuid=True), ForeignKey("workflow_instances.id", ondelete="CASCADE"), nullable=False)
    step_index = Column(String, nullable=False)
    step_name = Column(String(100))
    action = Column(String(50), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    comment = Column(String)
    rating = Column(String)
    metadata = Column(JSONB, default=dict)
