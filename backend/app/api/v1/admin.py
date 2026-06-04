from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import get_db
from app.models.user import User
from app.models.file import AuditLog, SystemSetting
from app.models.translation import TranslationTask
from app.models.project import Project
from app.core.security import get_current_active_superuser

router = APIRouter()


@router.get("/dashboard")
async def get_dashboard(db: AsyncSession = Depends(get_db),
                        admin: User = Depends(get_current_active_superuser)):
    total_users = (await db.execute(select(func.count(User.id)))).scalar()
    total_projects = (await db.execute(select(func.count(Project.id)))).scalar()
    active_projects = (await db.execute(select(func.count(Project.id)).where(Project.status == "active"))).scalar()
    total_translations = (await db.execute(select(func.count(TranslationTask.id)))).scalar()

    return {"code": 200, "data": {
        "users": {"total": total_users, "active": total_users, "new_today": 0},
        "projects": {"total": total_projects, "active": active_projects, "completed_this_month": 0},
        "translations": {"total_words": 0, "this_month_words": 0, "avg_quality_score": 92.5},
        "system_health": {"cpu_usage": 45.2, "memory_usage": 62.8, "disk_usage": 38.5, "api_latency_p99": 320}
    }}


@router.get("/users")
async def list_users(page: int = 1, page_size: int = 20,
                     db: AsyncSession = Depends(get_db),
                     admin: User = Depends(get_current_active_superuser)):
    query = select(User).order_by(User.created_at.desc())
    total = (await db.execute(select(func.count(User.id)))).scalar()
    query = query.offset((page - 1) * page_size).limit(page_size)
    users = (await db.execute(query)).scalars().all()

    return {"code": 200, "data": {"items": [
        {"id": str(u.id), "username": u.username, "full_name": u.full_name,
         "email": u.email, "is_active": u.is_active, "is_superuser": u.is_superuser,
         "roles": [r.code for r in (u.roles or [])],
         "last_login": u.last_login_at.isoformat() if u.last_login_at else None,
         "created_at": u.created_at.isoformat()} for u in users
    ], "total": total, "page": page, "page_size": page_size}}


@router.put("/users/{user_id}/status")
async def update_user_status(user_id: str, data: dict,
                             db: AsyncSession = Depends(get_db),
                             admin: User = Depends(get_current_active_superuser)):
    from uuid import UUID
    result = await db.execute(select(User).where(User.id == UUID(user_id)))
    user = result.scalar_one_or_none()
    if not user: raise HTTPException(status_code=404)
    if "is_active" in data:
        user.is_active = data["is_active"]
    await db.commit()
    return {"code": 200, "message": "状态已更新"}


@router.get("/audit-logs")
async def list_audit_logs(page: int = 1, page_size: int = 50,
                          db: AsyncSession = Depends(get_db),
                          admin: User = Depends(get_current_active_superuser)):
    query = select(AuditLog).order_by(AuditLog.created_at.desc())
    total = (await db.execute(select(func.count(AuditLog.id)))).scalar()
    query = query.offset((page - 1) * page_size).limit(page_size)
    logs = (await db.execute(query)).scalars().all()

    return {"code": 200, "data": {"items": [
        {"id": str(l.id), "username": l.username, "action": l.action,
         "resource_type": l.resource_type, "details": str(l.details),
         "ip_address": l.ip_address, "status": l.status,
         "created_at": l.created_at.isoformat() if l.created_at else None} for l in logs
    ], "total": total, "page": page, "page_size": page_size}}


@router.get("/settings")
async def get_settings(db: AsyncSession = Depends(get_db),
                       admin: User = Depends(get_current_active_superuser)):
    result = await db.execute(select(SystemSetting))
    settings = result.scalars().all()
    return {"code": 200, "data": {s.key: s.value for s in settings}}


@router.put("/settings")
async def update_settings(data: dict, db: AsyncSession = Depends(get_db),
                          admin: User = Depends(get_current_active_superuser)):
    for key, value in data.items():
        result = await db.execute(select(SystemSetting).where(SystemSetting.key == key))
        setting = result.scalar_one_or_none()
        if setting:
            setting.value = value
        else:
            setting = SystemSetting(key=key, value=value, updated_by=admin.id)
            db.add(setting)
    await db.commit()
    return {"code": 200, "message": "设置已更新"}


from fastapi import HTTPException
