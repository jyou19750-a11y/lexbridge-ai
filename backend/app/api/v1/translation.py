from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.translation import TranslationTask, TranslationSegment
from app.core.security import get_current_user
from app.schemas import CreateTranslationTask, UpdateSegmentRequest

router = APIRouter()


@router.post("/tasks")
async def create_task(request: CreateTranslationTask, db: AsyncSession = Depends(get_db),
                       user: User = Depends(get_current_user)):
    task = TranslationTask(
        project_id=request.project_id,
        name=request.name,
        source_lang=request.source_lang,
        target_lang=request.target_lang,
        source_file_id=request.source_file_id,
        terminology_base_id=request.terminology_base_id,
        use_tm=request.use_tm,
        engine_type=request.engine_type,
        options=request.options,
        created_by=user.id,
    )
    db.add(task)
    await db.commit()
    await db.refresh(task)

    return {"code": 200, "data": _task_to_dict(task)}


@router.get("/tasks")
async def list_tasks(
    status: Optional[str] = None,
    source_lang: Optional[str] = None,
    target_lang: Optional[str] = None,
    search: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    query = select(TranslationTask)
    count_query = select(func.count(TranslationTask.id))

    if status:
        query = query.where(TranslationTask.status == status)
        count_query = count_query.where(TranslationTask.status == status)
    if source_lang:
        query = query.where(TranslationTask.source_lang == source_lang)
        count_query = count_query.where(TranslationTask.source_lang == source_lang)
    if target_lang:
        query = query.where(TranslationTask.target_lang == target_lang)
        count_query = count_query.where(TranslationTask.target_lang == target_lang)
    if search:
        query = query.where(TranslationTask.name.ilike(f"%{search}%"))
        count_query = count_query.where(TranslationTask.name.ilike(f"%{search}%"))

    total = (await db.execute(count_query)).scalar()
    query = query.order_by(TranslationTask.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    tasks = result.scalars().all()

    return {
        "code": 200,
        "data": {
            "items": [_task_to_dict(t) for t in tasks],
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": (total + page_size - 1) // page_size
        }
    }


@router.get("/tasks/{task_id}")
async def get_task(task_id: UUID, db: AsyncSession = Depends(get_db),
                   user: User = Depends(get_current_user)):
    result = await db.execute(select(TranslationTask).where(TranslationTask.id == task_id))
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    return {"code": 200, "data": _task_to_dict(task)}


@router.post("/tasks/{task_id}/execute")
async def execute_task(task_id: UUID, db: AsyncSession = Depends(get_db),
                       user: User = Depends(get_current_user)):
    result = await db.execute(select(TranslationTask).where(TranslationTask.id == task_id))
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    task.status = "processing"
    await db.commit()

    return {"code": 200, "message": "翻译任务已启动"}


@router.get("/tasks/{task_id}/segments")
async def get_segments(
    task_id: UUID,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    status: Optional[str] = None,
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    query = select(TranslationSegment).where(TranslationSegment.task_id == task_id)
    count_query = select(func.count(TranslationSegment.id)).where(TranslationSegment.task_id == task_id)

    if status:
        query = query.where(TranslationSegment.status == status)
        count_query = count_query.where(TranslationSegment.status == status)
    if search:
        query = query.where(
            TranslationSegment.source_text.ilike(f"%{search}%") |
            TranslationSegment.translated_text.ilike(f"%{search}%")
        )

    total = (await db.execute(count_query)).scalar()
    query = query.order_by(TranslationSegment.segment_index).offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    segments = result.scalars().all()

    return {
        "code": 200,
        "data": {
            "items": [_segment_to_dict(s) for s in segments],
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": (total + page_size - 1) // page_size
        }
    }


@router.put("/segments/{segment_id}")
async def update_segment(segment_id: UUID, request: UpdateSegmentRequest,
                         db: AsyncSession = Depends(get_db),
                         user: User = Depends(get_current_user)):
    result = await db.execute(select(TranslationSegment).where(TranslationSegment.id == segment_id))
    segment = result.scalar_one_or_none()
    if not segment:
        raise HTTPException(status_code=404, detail="片段不存在")

    if request.translated_text is not None:
        segment.translated_text = request.translated_text
    if request.status is not None:
        segment.status = request.status
    if request.reviewer_notes is not None:
        segment.reviewer_notes = request.reviewer_notes

    await db.commit()
    return {"code": 200, "data": _segment_to_dict(segment)}


@router.delete("/tasks/{task_id}")
async def delete_task(task_id: UUID, db: AsyncSession = Depends(get_db),
                      user: User = Depends(get_current_user)):
    result = await db.execute(select(TranslationTask).where(TranslationTask.id == task_id))
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    await db.delete(task)
    await db.commit()
    return {"code": 200, "message": "已删除"}


@router.get("/languages")
async def get_languages(user: User = Depends(get_current_user)):
    languages = [
        {"code": "zh-CN", "name": "中文 (简体)"},
        {"code": "en-US", "name": "English"},
        {"code": "ja-JP", "name": "日本語"},
        {"code": "ko-KR", "name": "한국어"},
        {"code": "fr-FR", "name": "Français"},
        {"code": "de-DE", "name": "Deutsch"},
        {"code": "es-ES", "name": "Español"},
        {"code": "ru-RU", "name": "Русский"},
        {"code": "ar-SA", "name": "العربية"},
        {"code": "pt-BR", "name": "Português"},
    ]
    return {"code": 200, "data": languages}


def _task_to_dict(task: TranslationTask) -> dict:
    return {
        "id": str(task.id),
        "project_id": str(task.project_id) if task.project_id else None,
        "name": task.name,
        "source_lang": task.source_lang,
        "target_lang": task.target_lang,
        "source_file_id": str(task.source_file_id) if task.source_file_id else None,
        "source_format": task.source_format,
        "status": task.status,
        "word_count": task.word_count,
        "segment_count": task.segment_count,
        "translated_count": task.translated_count,
        "engine_type": task.engine_type,
        "use_tm": task.use_tm,
        "progress": task.progress,
        "confidence_score": task.confidence_score,
        "error_message": task.error_message,
        "created_by": str(task.created_by),
        "created_at": task.created_at.isoformat() if task.created_at else None,
        "updated_at": task.updated_at.isoformat() if task.updated_at else None,
    }


def _segment_to_dict(segment: TranslationSegment) -> dict:
    return {
        "id": str(segment.id),
        "task_id": str(segment.task_id),
        "segment_index": segment.segment_index,
        "source_text": segment.source_text,
        "translated_text": segment.translated_text,
        "status": segment.status,
        "confidence_score": segment.confidence_score,
        "term_matches": segment.term_matches or [],
        "reviewer_notes": segment.reviewer_notes,
        "updated_at": segment.updated_at.isoformat() if segment.updated_at else None,
    }
