from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.compare import CompareTask, AlignmentPair, CompareIssue
from app.core.security import get_current_user
from app.schemas import CreateCompareTask, UpdateIssueRequest

router = APIRouter()


@router.post("/tasks")
async def create_task(request: CreateCompareTask, db: AsyncSession = Depends(get_db),
                      user: User = Depends(get_current_user)):
    task = CompareTask(
        name=request.name,
        project_id=request.project_id,
        source_file_id=request.source_file_id,
        target_file_id=request.target_file_id,
        source_lang=request.source_lang,
        target_lang=request.target_lang,
        check_items=request.check_items,
        similarity_threshold=request.similarity_threshold,
        created_by=user.id,
    )
    db.add(task)
    await db.commit()
    await db.refresh(task)
    return {"code": 200, "data": _task_to_dict(task)}


@router.get("/tasks")
async def list_tasks(
    status: Optional[str] = None,
    search: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    query = select(CompareTask).order_by(CompareTask.created_at.desc())
    count_query = select(func.count(CompareTask.id))

    if status:
        query = query.where(CompareTask.status == status)
        count_query = count_query.where(CompareTask.status == status)
    if search:
        query = query.where(CompareTask.name.ilike(f"%{search}%"))
        count_query = count_query.where(CompareTask.name.ilike(f"%{search}%"))

    total = (await db.execute(count_query)).scalar()
    query = query.offset((page - 1) * page_size).limit(page_size)
    tasks = (await db.execute(query)).scalars().all()

    return {
        "code": 200,
        "data": {
            "items": [_task_to_dict(t) for t in tasks],
            "total": total, "page": page, "page_size": page_size,
            "pages": (total + page_size - 1) // page_size
        }
    }


@router.get("/tasks/{task_id}")
async def get_task(task_id: UUID, db: AsyncSession = Depends(get_db),
                   user: User = Depends(get_current_user)):
    result = await db.execute(select(CompareTask).where(CompareTask.id == task_id))
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    return {"code": 200, "data": _task_to_dict(task)}


@router.post("/tasks/{task_id}/execute")
async def execute_task(task_id: UUID, db: AsyncSession = Depends(get_db),
                       user: User = Depends(get_current_user)):
    result = await db.execute(select(CompareTask).where(CompareTask.id == task_id))
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404)
    task.status = "comparing"
    await db.commit()
    return {"code": 200, "message": "比对任务已启动"}


@router.get("/tasks/{task_id}/pairs")
async def get_pairs(task_id: UUID, page: int = 1, page_size: int = 100,
                    db: AsyncSession = Depends(get_db),
                    user: User = Depends(get_current_user)):
    query = select(AlignmentPair).where(AlignmentPair.task_id == task_id)
    total = (await db.execute(select(func.count(AlignmentPair.id)).where(AlignmentPair.task_id == task_id))).scalar()
    query = query.offset((page - 1) * page_size).limit(page_size)
    pairs = (await db.execute(query)).scalars().all()

    return {"code": 200, "data": {"items": [_pair_to_dict(p) for p in pairs], "total": total, "page": page, "page_size": page_size}}


@router.get("/tasks/{task_id}/issues")
async def get_issues(task_id: UUID, db: AsyncSession = Depends(get_db),
                     user: User = Depends(get_current_user)):
    result = await db.execute(select(CompareIssue).where(CompareIssue.task_id == task_id))
    issues = result.scalars().all()

    summary = {"total_issues": len(issues), "critical": 0, "high": 0, "medium": 0, "low": 0, "by_type": {}}
    for i in issues:
        if i.severity in summary:
            summary[i.severity] += 1
        summary["by_type"][i.issue_type] = summary["by_type"].get(i.issue_type, 0) + 1

    return {"code": 200, "data": {"summary": summary, "items": [_issue_to_dict(i) for i in issues]}}


@router.put("/issues/{issue_id}")
async def update_issue(issue_id: UUID, request: UpdateIssueRequest,
                       db: AsyncSession = Depends(get_db),
                       user: User = Depends(get_current_user)):
    result = await db.execute(select(CompareIssue).where(CompareIssue.id == issue_id))
    issue = result.scalar_one_or_none()
    if not issue:
        raise HTTPException(status_code=404)
    if request.status:
        issue.status = request.status
    if request.resolution_note:
        issue.resolution_note = request.resolution_note
    await db.commit()
    return {"code": 200, "data": _issue_to_dict(issue)}


@router.delete("/tasks/{task_id}")
async def delete_task(task_id: UUID, db: AsyncSession = Depends(get_db),
                      user: User = Depends(get_current_user)):
    result = await db.execute(select(CompareTask).where(CompareTask.id == task_id))
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404)
    await db.delete(task)
    await db.commit()
    return {"code": 200, "message": "已删除"}


def _task_to_dict(t: CompareTask) -> dict:
    return {
        "id": str(t.id), "name": t.name, "project_id": str(t.project_id) if t.project_id else None,
        "source_lang": t.source_lang, "target_lang": t.target_lang,
        "status": t.status, "total_pairs": t.total_pairs, "matched_pairs": t.matched_pairs,
        "issues_found": t.issues_found, "issues_resolved": t.issues_resolved,
        "progress": t.progress, "similarity_threshold": t.similarity_threshold,
        "created_by": str(t.created_by),
        "created_at": t.created_at.isoformat() if t.created_at else None,
        "updated_at": t.updated_at.isoformat() if t.updated_at else None,
    }


def _pair_to_dict(p: AlignmentPair) -> dict:
    return {
        "id": str(p.id), "task_id": str(p.task_id), "pair_index": p.pair_index,
        "source_segment": p.source_segment, "target_segment": p.target_segment,
        "similarity_score": p.similarity_score, "alignment_type": p.alignment_type,
        "is_reviewed": p.is_reviewed,
    }


def _issue_to_dict(i: CompareIssue) -> dict:
    return {
        "id": str(i.id), "task_id": str(i.task_id), "pair_id": str(i.pair_id) if i.pair_id else None,
        "issue_type": i.issue_type, "severity": i.severity,
        "source_text": i.source_text, "target_text": i.target_text,
        "description": i.description, "suggestion": i.suggestion,
        "position": i.position, "status": i.status,
    }
