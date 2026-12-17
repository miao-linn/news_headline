"""用户与令牌数据访问层（纯数据库操作）"""

from datetime import datetime
from typing import Any

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from models.user import User, UserToken


async def get_user_by_id(db: AsyncSession, user_id: int) -> User | None:
    stmt = select(User).where(User.id == user_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def get_user_by_username(db: AsyncSession, username: str) -> User | None:
    stmt = select(User).where(User.username == username)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def create_user(db: AsyncSession, username: str, hashed_password: str) -> User:
    user = User(username=username, password=hashed_password)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def upsert_user_token(
    db: AsyncSession,
    user_id: int,
    token: str,
    expires_at: datetime,
) -> UserToken:
    stmt = select(UserToken).where(UserToken.user_id == user_id)
    result = await db.execute(stmt)
    user_token = result.scalar_one_or_none()

    if user_token:
        user_token.token = token
        user_token.expires_at = expires_at
    else:
        user_token = UserToken(user_id=user_id, token=token, expires_at=expires_at)
        db.add(user_token)

    await db.commit()
    await db.refresh(user_token)
    return user_token


async def get_user_by_token(db: AsyncSession, token: str) -> User | None:
    stmt = (
        select(User)
        .join(UserToken, UserToken.user_id == User.id)
        .where(UserToken.token == token, UserToken.expires_at >= datetime.now())
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def update_user_fields(
    db: AsyncSession,
    user_id: int,
    fields: dict[str, Any],
) -> User | None:
    if fields:
        stmt = update(User).where(User.id == user_id).values(**fields)
        result = await db.execute(stmt)
        await db.commit()
        if result.rowcount == 0:
            return None
    return await get_user_by_id(db, user_id)


async def update_user_password(
    db: AsyncSession,
    user: User,
    hashed_password: str,
) -> User:
    user.password = hashed_password
    await db.commit()
    await db.refresh(user)
    return user
