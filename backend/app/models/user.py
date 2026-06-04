from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Table
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from app.models.base import BaseModel


user_roles = Table(
    "user_roles",
    BaseModel.metadata,
    Column("user_id", UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
    Column("role_id", UUID(as_uuid=True), ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
)


class User(BaseModel):
    __tablename__ = "users"

    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=False)
    avatar_url = Column(String(500))
    phone = Column(String(30))
    org_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id"))
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    last_login_at = Column(DateTime)
    last_login_ip = Column(String(45))
    password_changed_at = Column(DateTime)

    roles = relationship("Role", secondary=user_roles, back_populates="users", lazy="selectin")
    organization = relationship("Organization", back_populates="users", lazy="selectin")


class Organization(BaseModel):
    __tablename__ = "organizations"

    name = Column(String(255), nullable=False)
    code = Column(String(50), unique=True, nullable=False)
    parent_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id"))
    type = Column(String(20), default="company")
    contact_email = Column(String(255))
    contact_phone = Column(String(50))
    address = Column(String)
    is_active = Column(Boolean, default=True)

    users = relationship("User", back_populates="organization")
