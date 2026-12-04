from fastapi import HTTPException, Header, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_conf import get_db_session
from crud import users


# 根据 Token 查询用户, 返回用户
async def get_current_user(
    authorization: str = Header(..., alias='Authorization'),
    db_session: AsyncSession = Depends(get_db_session)
):
    # # Bearer xxx   前端已经去掉了 Bearer
    # token = authorization.split(' ')[1]
    token = authorization.replace('Bearer ', '')

    user = await users.get_user_by_token(db_session, token)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="无效令牌或已过期令牌")
        
    return user