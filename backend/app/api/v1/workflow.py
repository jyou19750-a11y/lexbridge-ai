from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.project import Workflow, WorkflowInstance, WorkflowLog
from app.core.security import get_current_user
from app.schemas import CreateWorkflowDefinition, WorkflowAction

router = APIRouter()


@router.post("/definitions")
async def create_definition(request: CreateWorkflowDefinition,
                            db: AsyncSession = Depends(get_db),
                            user: User = Depends(get_current_user)):
    wf = Workflow(name=request.name, description=request.description,
                  steps=request.steps, created_by=user.id)
    db.add(wf)
    await db.commit()
    await db.refresh(wf)
    return {"code": 200, "data": _wf_to_dict(wf)}


@router.get("/definitions")
async def list_definitions(db: AsyncSession = Depends(get_db),
                           user: User = Depends(get_current_user)):
    result = await db.execute(select(Workflow).order_by(Workflow.created_at.desc()))
    workflows = result.scalars().all()
    return {"code": 200, "data": {"items": [_wf_to_dict(w) for w in workflows]}}


@router.get("/instances")
async def list_instances(db: AsyncSession = Depends(get_db),
                         user: User = Depends(get_current_user)):
    result = await db.execute(select(WorkflowInstance).order_by(WorkflowInstance.created_at.desc()))
    instances = result.scalars().all()
    return {"code": 200, "data": {"items": [_instance_to_dict(i) for i in instances]}}


@router.get("/instances/{instance_id}")
async def get_instance(instance_id: UUID, db: AsyncSession = Depends(get_db),
                       user: User = Depends(get_current_user)):
    result = await db.execute(select(WorkflowInstance).where(WorkflowInstance.id == instance_id))
    instance = result.scalar_one_or_none()
    if not instance: raise HTTPException(status_code=404)
    return {"code": 200, "data": _instance_to_dict(instance)}


@router.post("/instances/{instance_id}/approve")
async def approve(instance_id: UUID, action: WorkflowAction = WorkflowAction(),
                  db: AsyncSession = Depends(get_db),
                  user: User = Depends(get_current_user)):
    result = await db.execute(select(WorkflowInstance).where(WorkflowInstance.id == instance_id))
    instance = result.scalar_one_or_none()
    if not instance: raise HTTPException(status_code=404)
    log = WorkflowLog(instance_id=instance_id, step_index=instance.current_step,
                      step_name="审批", action="approve", user_id=user.id, comment=action.comment)
    db.add(log)
    await db.commit()
    return {"code": 200, "message": "已通过"}


@router.post("/instances/{instance_id}/reject")
async def reject(instance_id: UUID, action: WorkflowAction,
                 db: AsyncSession = Depends(get_db),
                 user: User = Depends(get_current_user)):
    result = await db.execute(select(WorkflowInstance).where(WorkflowInstance.id == instance_id))
    instance = result.scalar_one_or_none()
    if not instance: raise HTTPException(status_code=404)
    log = WorkflowLog(instance_id=instance_id, step_index=instance.current_step,
                      step_name="审批", action="reject", user_id=user.id, comment=action.comment)
    db.add(log)
    instance.status = "rejected"
    await db.commit()
    return {"code": 200, "message": "已驳回"}


@router.get("/instances/{instance_id}/logs")
async def get_logs(instance_id: UUID, db: AsyncSession = Depends(get_db),
                   user: User = Depends(get_current_user)):
    result = await db.execute(
        select(WorkflowLog).where(WorkflowLog.instance_id == instance_id).order_by(WorkflowLog.created_at)
    )
    logs = result.scalars().all()
    return {"code": 200, "data": [_log_to_dict(l) for l in logs]}


def _wf_to_dict(w: Workflow) -> dict:
    return {"id": str(w.id), "name": w.name, "description": w.description,
            "steps": w.steps, "is_active": w.is_active,
            "created_at": w.created_at.isoformat() if w.created_at else None}


def _instance_to_dict(i: WorkflowInstance) -> dict:
    return {"id": str(i.id), "workflow_id": str(i.workflow_id),
            "target_type": i.target_type, "target_id": str(i.target_id),
            "current_step": i.current_step, "total_steps": i.total_steps,
            "status": i.status, "assigned_to": str(i.assigned_to) if i.assigned_to else None,
            "created_at": i.created_at.isoformat() if i.created_at else None}


def _log_to_dict(l: WorkflowLog) -> dict:
    return {"id": str(l.id), "instance_id": str(l.instance_id),
            "step_index": l.step_index, "step_name": l.step_name,
            "action": l.action, "user_id": str(l.user_id),
            "comment": l.comment, "created_at": l.created_at.isoformat() if l.created_at else None}
