from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.project import Project, ProjectMember
from app.core.security import get_current_user
from app.schemas import CreateProject, AddMemberRequest

router = APIRouter()


@router.post("")
async def create_project(request: CreateProject, db: AsyncSession = Depends(get_db),
                         user: User = Depends(get_current_user)):
    project = Project(
        name=request.name, description=request.description,
        owner_id=user.id, source_lang=request.source_lang,
        target_lang=request.target_lang, deadline=request.deadline,
        terminology_base_ids=request.terminology_base_ids
    )
    db.add(project)
    # Add creator as member
    member = ProjectMember(project_id=project.id, user_id=user.id, role="project_manager")
    db.add(member)
    await db.commit()
    await db.refresh(project)
    return {"code": 200, "data": _project_to_dict(project)}


@router.get("")
async def list_projects(page: int = 1, page_size: int = 20,
                        db: AsyncSession = Depends(get_db),
                        user: User = Depends(get_current_user)):
    query = select(Project).order_by(Project.created_at.desc())
    total = (await db.execute(select(func.count(Project.id)))).scalar()
    query = query.offset((page - 1) * page_size).limit(page_size)
    projects = (await db.execute(query)).scalars().all()
    return {"code": 200, "data": {"items": [_project_to_dict(p) for p in projects], "total": total, "page": page, "page_size": page_size}}


@router.get("/{project_id}")
async def get_project(project_id: UUID, db: AsyncSession = Depends(get_db),
                      user: User = Depends(get_current_user)):
    result = await db.execute(select(Project).where(Project.id == project_id))
    project = result.scalar_one_or_none()
    if not project: raise HTTPException(status_code=404)
    return {"code": 200, "data": _project_to_dict(project)}


@router.get("/{project_id}/members")
async def get_members(project_id: UUID, db: AsyncSession = Depends(get_db),
                      user: User = Depends(get_current_user)):
    result = await db.execute(select(ProjectMember).where(ProjectMember.project_id == project_id))
    members = result.scalars().all()
    return {"code": 200, "data": [_member_to_dict(m) for m in members]}


@router.post("/{project_id}/members")
async def add_member(project_id: UUID, request: AddMemberRequest,
                     db: AsyncSession = Depends(get_db),
                     user: User = Depends(get_current_user)):
    member = ProjectMember(project_id=project_id, user_id=request.user_id, role=request.role)
    db.add(member)
    await db.commit()
    return {"code": 200, "data": _member_to_dict(member)}


@router.delete("/{project_id}")
async def delete_project(project_id: UUID, db: AsyncSession = Depends(get_db),
                         user: User = Depends(get_current_user)):
    result = await db.execute(select(Project).where(Project.id == project_id))
    project = result.scalar_one_or_none()
    if not project: raise HTTPException(status_code=404)
    await db.delete(project)
    await db.commit()
    return {"code": 200, "message": "已删除"}


def _project_to_dict(p: Project) -> dict:
    return {"id": str(p.id), "name": p.name, "description": p.description,
            "owner_id": str(p.owner_id), "source_lang": p.source_lang,
            "target_lang": p.target_lang, "status": p.status,
            "deadline": p.deadline.isoformat() if p.deadline else None,
            "member_count": len(p.members) if p.members else 0,
            "created_at": p.created_at.isoformat() if p.created_at else None,
            "updated_at": p.updated_at.isoformat() if p.updated_at else None}


def _member_to_dict(m: ProjectMember) -> dict:
    return {"id": str(m.id), "user_id": str(m.user_id), "role": m.role,
            "joined_at": m.joined_at.isoformat() if m.joined_at else None}
