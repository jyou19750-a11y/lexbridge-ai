from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from uuid import UUID


# Common
class ApiResponse(BaseModel):
    code: int = 200
    message: str = "success"
    data: Optional[dict] = None
    request_id: Optional[str] = None


class PaginatedResponse(BaseModel):
    items: list
    total: int
    page: int
    page_size: int
    pages: int


# Auth
class LoginRequest(BaseModel):
    username: str
    password: str
    remember_me: bool = False


class RegisterRequest(BaseModel):
    username: str
    email: EmailStr
    password: str
    full_name: str
    organization: Optional[str] = None


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class UserResponse(BaseModel):
    id: UUID
    username: str
    email: str
    full_name: str
    avatar_url: Optional[str] = None
    roles: List[str] = []
    permissions: List[str] = []

    class Config:
        from_attributes = True


# Translation
class CreateTranslationTask(BaseModel):
    project_id: Optional[UUID] = None
    name: str
    source_lang: str
    target_lang: str
    source_file_id: UUID
    terminology_base_id: Optional[UUID] = None
    use_tm: bool = True
    engine_type: str = "llm"
    options: dict = {}


class UpdateSegmentRequest(BaseModel):
    translated_text: Optional[str] = None
    status: Optional[str] = None
    reviewer_notes: Optional[str] = None


# Compare
class CreateCompareTask(BaseModel):
    project_id: Optional[UUID] = None
    name: str
    source_file_id: UUID
    target_file_id: UUID
    source_lang: str
    target_lang: str
    check_items: List[str]
    similarity_threshold: float = 0.85


class UpdateIssueRequest(BaseModel):
    status: Optional[str] = None
    resolution_note: Optional[str] = None


# Risk
class CreateRiskAnalysis(BaseModel):
    project_id: Optional[UUID] = None
    compare_task_id: Optional[UUID] = None
    source_file_id: UUID
    target_file_id: UUID
    source_lang: str
    target_lang: str
    risk_rules: List[str] = ["all"]


# Terminology
class CreateTermBase(BaseModel):
    name: str
    description: Optional[str] = None
    source_lang: str
    target_langs: List[str]
    is_public: bool = False


class CreateTermEntry(BaseModel):
    base_id: UUID
    category_id: Optional[UUID] = None
    source_term: str
    target_terms: dict
    definition: Optional[str] = None
    domain: Optional[str] = None
    notes: Optional[str] = None


# Project
class CreateProject(BaseModel):
    name: str
    description: Optional[str] = None
    source_lang: str
    target_lang: str
    deadline: Optional[datetime] = None
    terminology_base_ids: List[UUID] = []


class AddMemberRequest(BaseModel):
    user_id: UUID
    role: str


# Workflow
class CreateWorkflowDefinition(BaseModel):
    name: str
    description: Optional[str] = None
    steps: List[dict]


class WorkflowAction(BaseModel):
    comment: Optional[str] = None
    rating: Optional[int] = None
    reject_reasons: Optional[List[str]] = None
