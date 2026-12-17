"""用户业务逻辑层"""

from datetime import datetime, timedelta
import uuid

from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import settings
from core.exceptions import AppException
from core.security import hash_password, verify_password
from crud import user as user_crud
from models.user import User
from schemas.user import (
    UserAuthRequest,
    UserAuthResponse,
    UserInfoResponse,
    UserUpdatePasswordRequest,
    UserUpdateRequest,
)


async def _issue_token(db: AsyncSession, user_id: int) -> str:
    token = str(uuid.uuid4())
    expires_at = datetime.now() + timedelta(days=settings.token_expire_days)
    await user_crud.upsert_user_token(db, user_id, token, expires_at)
    return token


async def register(db: AsyncSession, payload: UserAuthRequest) -> UserAuthResponse:
    existing = await user_crud.get_user_by_username(db, payload.username)
    if existing:
        raise AppException(status.HTTP_400_BAD_REQUEST, '用户已存在')

    user = await user_crud.create_user(
        db,
        username=payload.username,
        hashed_password=hash_password(payload.password),
    )
    token = await _issue_token(db, user.id)
    return UserAuthResponse(
        token=token,
        user_info=UserInfoResponse.model_validate(user),
    )


async def login(db: AsyncSession, payload: UserAuthRequest) -> UserAuthResponse:
    user = await user_crud.get_user_by_username(db, payload.username)
    if not user or not verify_password(payload.password, user.password):
        raise AppException(status.HTTP_401_UNAUTHORIZED, '用户名或密码错误')

    token = await _issue_token(db, user.id)
    return UserAuthResponse(
        token=token,
        user_info=UserInfoResponse.model_validate(user),
    )


async def update_profile(
    db: AsyncSession,
    user: User,
    payload: UserUpdateRequest,
) -> UserInfoResponse:
    fields = payload.model_dump(exclude_unset=True, exclude_none=True)
    updated_user = await user_crud.update_user_fields(db, user.id, fields)
    if not updated_user:
        raise AppException(status.HTTP_404_NOT_FOUND, '用户不存在')

    return UserInfoResponse.model_validate(updated_user)


async def update_password(
    db: AsyncSession,
    user: User,
    payload: UserUpdatePasswordRequest,
) -> None:
    if not verify_password(payload.old_password, user.password):
        raise AppException(status.HTTP_400_BAD_REQUEST, '原密码错误')

    await user_crud.update_user_password(db, user, hash_password(payload.new_password))
