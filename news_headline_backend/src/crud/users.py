from datetime import datetime, timedelta
import uuid

from fastapi import HTTPException
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from models.users import User, UserToken
from schemas.users import UserUpdatePasswordRequest, UserRequest, UserUpdateRequest
from utils import security


async def get_user_by_username(
    db_session: AsyncSession,
    username: str
):
    stmt = select(User).where(User.username == username)
    result = await db_session.execute(stmt)
    return result.scalar_one_or_none()


async def create_user(
    db_session: AsyncSession,
    user_data: UserRequest
):
    hashed_password = security.get_hash_password(user_data.password)
    user = User(username=user_data.username, password=hashed_password)
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


async def create_token(
    db_session: AsyncSession,
    user_id: int
):
    # 生成token + 过期时间 → 查询数据库是否存在token, 有则更新, 没有则添加
    token = str(uuid.uuid4())
    expires_at = datetime.now() + timedelta(days=7)

    stmt = select(UserToken).where(UserToken.user_id == user_id)
    result = await db_session.execute(stmt)
    user_token = result.scalar_one_or_none()

    if user_token:
        user_token.token = token
        user_token.expires_at = expires_at
    else:
        user_token = UserToken(user_id=user_id, token=token, expires_at=expires_at)
        db_session.add(user_token)
        
    await db_session.commit()

    return token


async def authenticate_user(
    db_session: AsyncSession,
    username: str,
    password: str
):
    user = await get_user_by_username(db_session, username)
    if not user or not security.verify_password(password, user.password):
        return None
    
    return user


async def get_user_by_token(
    db_session: AsyncSession,
    token: str
):
    stmt = select(UserToken).where(UserToken.token == token)
    result = await db_session.execute(stmt)
    db_token = result.scalar_one_or_none()

    if not db_token or db_token.expires_at < datetime.now():
        return None

    stmt = select(User).where(User.id == db_token.user_id)
    result = await db_session.execute(stmt)
    return result.scalar_one_or_none()


# 更新用户信息
async def update_user_info(
    db_session: AsyncSession,
    username: str,
    user_data: UserUpdateRequest
):
    stmt = update(User).where(User.username == username).values(**user_data.model_dump(
        exclude_unset=True,
        exclude_none=True
    ))
    result = await db_session.execute(stmt)
    await db_session.commit()

    if result.rowcount == 0:  # 没有更新任何数据
        raise HTTPException(status_code=404, detail='用户不存在')

    update_user = await get_user_by_username(db_session, username)
    return update_user


async def update_password(
    db_session: AsyncSession,
    user: User,
    password_data: UserUpdatePasswordRequest
):
    if not security.verify_password(password_data.old_password, user.password):
        return False

    hashed_new_pwd = security.get_hash_password(password_data.new_password)
    user.password = hashed_new_pwd
    # # 由 SQLAlchemy 真正接管 User 对象, 确保 commit
    # # 规避 session 过期或关闭导致的不能提交的问题
    # db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return True

