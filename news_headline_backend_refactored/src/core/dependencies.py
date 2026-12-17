"""FastAPI 公共依赖注入定义"""

from typing import Annotated

from fastapi import Depends, Security, status
from fastapi.security import APIKeyHeader
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db_session
from core.exceptions import AppException
from crud import user as user_crud
from models.user import User

# 使用 APIKeyHeader：既兼容前端直接传 token / Bearer <token>，又能在 Swagger UI /docs 中点击 Authorize 测试
auth_header_scheme = APIKeyHeader(name='Authorization', auto_error=False)

DbSession = Annotated[AsyncSession, Depends(get_db_session)]


async def get_current_user(
    db: DbSession,
    authorization: str | None = Security(auth_header_scheme),
) -> User:
    """从请求头 Authorization 中解析 Token 并返回当前登录用户"""
    if not authorization:
        raise AppException(status.HTTP_401_UNAUTHORIZED, '未提供认证令牌')

    token = authorization.removeprefix('Bearer ').strip()
    if not token:
        raise AppException(status.HTTP_401_UNAUTHORIZED, '无效令牌或已过期令牌')

    user = await user_crud.get_user_by_token(db, token)
    if not user:
        raise AppException(status.HTTP_401_UNAUTHORIZED, '无效令牌或已过期令牌')

    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
