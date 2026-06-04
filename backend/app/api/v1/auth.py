from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.user import User
from app.core.security import (
    verify_password, get_password_hash,
    create_access_token, create_refresh_token,
    get_current_user, decode_token
)
from app.schemas import (
    LoginRequest, RegisterRequest, TokenResponse, UserResponse
)
from datetime import timedelta

router = APIRouter()


@router.post("/login")
async def login(request: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == request.username))
    user = result.scalar_one_or_none()

    if not user or not verify_password(request.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误")

    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="账户已被禁用")

    # Get user permissions
    permissions = []
    if not user.is_superuser:
        from app.models.role import Role, Permission
        result = await db.execute(
            select(Permission.code)
            .join(Role.permissions)
            .join(Role.users)
            .where(User.id == user.id)
            .distinct()
        )
        permissions = [p[0] for p in result.all()]

    roles = [r.code for r in user.roles] if user.roles else []

    token_data = TokenResponse(
        access_token=create_access_token(subject=str(user.id)),
        refresh_token=create_refresh_token(subject=str(user.id)),
        expires_in=3600
    )

    return {
        "code": 200,
        "message": "success",
        "data": {
            **token_data.model_dump(),
            "user": UserResponse(
                id=user.id,
                username=user.username,
                email=user.email,
                full_name=user.full_name,
                roles=roles,
                permissions=permissions
            ).model_dump()
        }
    }


@router.post("/register")
async def register(request: RegisterRequest, db: AsyncSession = Depends(get_db)):
    # Check existing user
    result = await db.execute(
        select(User).where((User.username == request.username) | (User.email == request.email))
    )
    if result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="用户名或邮箱已存在")

    user = User(
        username=request.username,
        email=request.email,
        password_hash=get_password_hash(request.password),
        full_name=request.full_name,
    )
    db.add(user)
    await db.commit()

    return {"code": 200, "message": "注册成功"}


@router.post("/refresh")
async def refresh(data: dict, db: AsyncSession = Depends(get_db)):
    refresh_token = data.get("refresh_token")
    payload = decode_token(refresh_token)
    if payload.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="无效的刷新令牌")

    access_token = create_access_token(subject=payload["sub"])
    return {"code": 200, "data": {"access_token": access_token}}


@router.post("/logout")
async def logout(current_user: User = Depends(get_current_user)):
    return {"code": 200, "message": "已登出"}


@router.get("/me")
async def get_me(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    permissions = []
    if not current_user.is_superuser:
        from app.models.role import Role, Permission
        result = await db.execute(
            select(Permission.code)
            .join(Role.permissions)
            .join(Role.users)
            .where(User.id == current_user.id)
            .distinct()
        )
        permissions = [p[0] for p in result.all()]

    roles = [r.code for r in current_user.roles] if current_user.roles else []

    return {
        "code": 200,
        "data": UserResponse(
            id=current_user.id,
            username=current_user.username,
            email=current_user.email,
            full_name=current_user.full_name,
            roles=roles,
            permissions=permissions
        ).model_dump()
    }
