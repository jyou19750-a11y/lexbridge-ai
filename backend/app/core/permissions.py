from typing import List
from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.user import User
from app.models.role import Role, Permission
from app.core.security import get_current_user


class PermissionChecker:
    def __init__(self, permissions: List[str]):
        self.permissions = permissions

    async def __call__(self, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
        if current_user.is_superuser:
            return current_user

        # Get user's permissions via roles
        result = await db.execute(
            select(Permission.code)
            .join(Role.permissions)
            .join(Role.users)
            .where(User.id == current_user.id)
            .distinct()
        )
        user_permissions = {p[0] for p in result.all()}

        for perm in self.permissions:
            if perm not in user_permissions:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"缺少权限: {perm}"
                )

        return current_user


def require_permissions(*permissions: str):
    return PermissionChecker(list(permissions))
