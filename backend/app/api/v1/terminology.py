from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.terminology import TerminologyBase, TermEntry, TermCategory
from app.core.security import get_current_user
from app.schemas import CreateTermBase, CreateTermEntry

router = APIRouter()


@router.post("/bases")
async def create_base(request: CreateTermBase, db: AsyncSession = Depends(get_db),
                      user: User = Depends(get_current_user)):
    base = TerminologyBase(
        name=request.name, description=request.description,
        source_lang=request.source_lang, target_langs=request.target_langs,
        owner_id=user.id, is_public=request.is_public
    )
    db.add(base)
    await db.commit()
    await db.refresh(base)
    return {"code": 200, "data": _base_to_dict(base)}


@router.get("/bases")
async def list_bases(page: int = 1, page_size: int = 20,
                     db: AsyncSession = Depends(get_db),
                     user: User = Depends(get_current_user)):
    query = select(TerminologyBase).order_by(TerminologyBase.created_at.desc())
    total = (await db.execute(select(func.count(TerminologyBase.id)))).scalar()
    query = query.offset((page - 1) * page_size).limit(page_size)
    bases = (await db.execute(query)).scalars().all()
    return {"code": 200, "data": {"items": [_base_to_dict(b) for b in bases], "total": total, "page": page, "page_size": page_size}}


@router.get("/bases/{base_id}")
async def get_base(base_id: UUID, db: AsyncSession = Depends(get_db),
                   user: User = Depends(get_current_user)):
    result = await db.execute(select(TerminologyBase).where(TerminologyBase.id == base_id))
    base = result.scalar_one_or_none()
    if not base:
        raise HTTPException(status_code=404)
    return {"code": 200, "data": _base_to_dict(base)}


@router.get("/bases/{base_id}/entries")
async def get_entries(base_id: UUID, page: int = 1, page_size: int = 50,
                      db: AsyncSession = Depends(get_db),
                      user: User = Depends(get_current_user)):
    query = select(TermEntry).where(TermEntry.base_id == base_id)
    total = (await db.execute(select(func.count(TermEntry.id)).where(TermEntry.base_id == base_id))).scalar()
    query = query.offset((page - 1) * page_size).limit(page_size)
    entries = (await db.execute(query)).scalars().all()
    return {"code": 200, "data": {"items": [_entry_to_dict(e) for e in entries], "total": total, "page": page, "page_size": page_size}}


@router.post("/entries")
async def create_entry(request: CreateTermEntry, db: AsyncSession = Depends(get_db),
                       user: User = Depends(get_current_user)):
    entry = TermEntry(
        base_id=request.base_id, source_term=request.source_term,
        source_term_normalized=request.source_term.lower(),
        target_terms=request.target_terms, definition=request.definition,
        domain=request.domain, notes=request.notes, created_by=user.id
    )
    db.add(entry)
    # Update base entry count
    result = await db.execute(select(TerminologyBase).where(TerminologyBase.id == request.base_id))
    base = result.scalar_one_or_none()
    if base:
        base.entry_count = (base.entry_count or 0) + 1
    await db.commit()
    await db.refresh(entry)
    return {"code": 200, "data": _entry_to_dict(entry)}


@router.delete("/entries/{entry_id}")
async def delete_entry(entry_id: UUID, db: AsyncSession = Depends(get_db),
                       user: User = Depends(get_current_user)):
    result = await db.execute(select(TermEntry).where(TermEntry.id == entry_id))
    entry = result.scalar_one_or_none()
    if not entry:
        raise HTTPException(status_code=404)
    await db.delete(entry)
    await db.commit()
    return {"code": 200, "message": "已删除"}


@router.delete("/bases/{base_id}")
async def delete_base(base_id: UUID, db: AsyncSession = Depends(get_db),
                      user: User = Depends(get_current_user)):
    result = await db.execute(select(TerminologyBase).where(TerminologyBase.id == base_id))
    base = result.scalar_one_or_none()
    if not base:
        raise HTTPException(status_code=404)
    await db.delete(base)
    await db.commit()
    return {"code": 200, "message": "已删除"}


def _base_to_dict(b: TerminologyBase) -> dict:
    return {"id": str(b.id), "name": b.name, "description": b.description,
            "source_lang": b.source_lang, "target_langs": b.target_langs,
            "owner_id": str(b.owner_id), "is_public": b.is_public,
            "entry_count": b.entry_count,
            "created_at": b.created_at.isoformat() if b.created_at else None}


def _entry_to_dict(e: TermEntry) -> dict:
    return {"id": str(e.id), "base_id": str(e.base_id), "source_term": e.source_term,
            "target_terms": e.target_terms, "definition": e.definition,
            "domain": e.domain, "status": e.status,
            "created_at": e.created_at.isoformat() if e.created_at else None}
