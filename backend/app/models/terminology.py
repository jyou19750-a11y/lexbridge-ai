from sqlalchemy import Column, String, Integer, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.models.base import BaseModel


class TerminologyBase(BaseModel):
    __tablename__ = "terminology_bases"

    name = Column(String(255), nullable=False)
    description = Column(String)
    source_lang = Column(String(10), nullable=False)
    target_langs = Column(JSONB, nullable=False)
    owner_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    org_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id"))
    is_public = Column(Boolean, default=False)
    entry_count = Column(Integer, default=0)

    entries = relationship("TermEntry", back_populates="base", lazy="selectin", cascade="all, delete-orphan")
    categories = relationship("TermCategory", back_populates="base", lazy="selectin", cascade="all, delete-orphan")


class TermCategory(BaseModel):
    __tablename__ = "term_categories"

    base_id = Column(UUID(as_uuid=True), ForeignKey("terminology_bases.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(100), nullable=False)
    parent_id = Column(UUID(as_uuid=True), ForeignKey("term_categories.id"))
    sort_order = Column(Integer, default=0)

    base = relationship("TerminologyBase", back_populates="categories")
    entries = relationship("TermEntry", back_populates="category")


class TermEntry(BaseModel):
    __tablename__ = "term_entries"

    base_id = Column(UUID(as_uuid=True), ForeignKey("terminology_bases.id", ondelete="CASCADE"), nullable=False)
    category_id = Column(UUID(as_uuid=True), ForeignKey("term_categories.id", ondelete="SET NULL"))
    source_term = Column(String(500), nullable=False)
    source_term_normalized = Column(String(500), nullable=False)
    target_terms = Column(JSONB, nullable=False, default=dict)
    definition = Column(String)
    domain = Column(String(100))
    examples = Column(JSONB, default=list)
    notes = Column(String)
    tags = Column(JSONB, default=list)
    status = Column(String(20), default="approved")
    version = Column(Integer, default=1)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    updated_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))

    base = relationship("TerminologyBase", back_populates="entries")
    category = relationship("TermCategory", back_populates="entries")
