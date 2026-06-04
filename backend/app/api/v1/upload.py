from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID
import hashlib
import os
from app.database import get_db
from app.models.user import User
from app.models.file import UploadedFile
from app.core.security import get_current_user
from app.config import get_settings

router = APIRouter()
settings = get_settings()


@router.post("/file")
async def upload_file(file: UploadFile = File(...),
                      db: AsyncSession = Depends(get_db),
                      user: User = Depends(get_current_user)):
    # Validate file type
    ext = file.filename.split(".")[-1].lower() if "." in file.filename else ""
    if ext not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=415, detail=f"不支持的文件格式: .{ext}")

    # Validate file size
    content = await file.read()
    if len(content) > settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024:
        raise HTTPException(status_code=413, detail=f"文件大小超过限制: {settings.MAX_UPLOAD_SIZE_MB}MB")

    file_hash = hashlib.sha256(content).hexdigest()

    # Generate storage path
    storage_path = f"uploads/{user.id}/{file_hash[:2]}/{file_hash}/{file.filename}"

    # Store file info in DB
    uploaded = UploadedFile(
        original_name=file.filename,
        storage_path=storage_path,
        storage_type="minio",
        mime_type=file.content_type,
        file_size=len(content),
        file_hash=file_hash,
        uploaded_by=user.id,
    )
    db.add(uploaded)
    await db.commit()
    await db.refresh(uploaded)

    return {"code": 200, "data": {
        "id": str(uploaded.id),
        "original_name": uploaded.original_name,
        "mime_type": uploaded.mime_type,
        "file_size": uploaded.file_size,
        "file_hash": uploaded.file_hash,
        "created_at": uploaded.created_at.isoformat()
    }}


@router.get("/files/{file_id}")
async def get_file_info(file_id: UUID, db: AsyncSession = Depends(get_db),
                        user: User = Depends(get_current_user)):
    result = await db.execute(select(UploadedFile).where(UploadedFile.id == file_id))
    f = result.scalar_one_or_none()
    if not f:
        raise HTTPException(status_code=404, detail="文件不存在")
    return {"code": 200, "data": {
        "id": str(f.id), "original_name": f.original_name,
        "mime_type": f.mime_type, "file_size": f.file_size, "created_at": f.created_at.isoformat()
    }}


@router.delete("/files/{file_id}")
async def delete_file(file_id: UUID, db: AsyncSession = Depends(get_db),
                      user: User = Depends(get_current_user)):
    result = await db.execute(select(UploadedFile).where(UploadedFile.id == file_id))
    f = result.scalar_one_or_none()
    if not f:
        raise HTTPException(status_code=404)
    await db.delete(f)
    await db.commit()
    return {"code": 200, "message": "已删除"}
