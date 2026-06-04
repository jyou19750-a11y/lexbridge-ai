from sqlalchemy import Column, String, BigInteger, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.models.base import BaseModel


class UploadedFile(BaseModel):
    __tablename__ = "uploaded_files"

    original_name = Column(String(500), nullable=False)
    storage_path = Column(String(500), nullable=False)
    storage_type = Column(String(20), default="minio")
    mime_type = Column(String(100))
    file_size = Column(BigInteger)
    file_hash = Column(String(64))
    uploaded_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    is_public = Column(Boolean, default=False)
    metadata = Column(JSONB, default=dict)


class AuditLog(BaseModel):
    __tablename__ = "audit_logs"

    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    username = Column(String(50))
    action = Column(String(100), nullable=False)
    resource_type = Column(String(50))
    resource_id = Column(UUID(as_uuid=True))
    ip_address = Column(String(45))
    user_agent = Column(String)
    details = Column(JSONB, default=dict)
    status = Column(String(20))


class SystemSetting(BaseModel):
    __tablename__ = "system_settings"

    key = Column(String(100), unique=True, nullable=False)
    value = Column(JSONB, nullable=False)
    description = Column(String)
    updated_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
