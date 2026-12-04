from fastapi import Depends
from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession 

from models.favorite import Favorite
from models.news import News
from models.users import User
from utils.auth import get_current_user


async def is_news_favorited(
    db_session: AsyncSession,
    news_id: int,
    user_id: int
):
    stmt = select(Favorite).where(Favorite.news_id == news_id, Favorite.user_id == user_id)
    result = await db_session.execute(stmt)
    # 是否有收藏记录
    return result.scalar_one_or_none() is not None


async def add_news_favorite(
    db_session: AsyncSession,
    user_id: int,
    news_id: int
):
    favorite = Favorite(news_id=news_id, user_id=user_id)
    db_session.add(favorite)
    await db_session.commit()
    await db_session.refresh(favorite)

    return favorite


async def remove_news_favorite(
    db_session: AsyncSession,
    user_id: int,
    news_id: int
):
    stmt = delete(Favorite).where(Favorite.user_id == user_id, Favorite.news_id == news_id)
    result = await db_session.execute(stmt)
    await db_session.commit()
    return result.rowcount > 0


# 获取某个用户的收藏列表 + 分页功能
async def get_favorite_list(
    db_session: AsyncSession,
    user_id: int,
    page: int = 1,
    page_size: int = 10
):
    # 总量 + 收藏的新闻列表
    count_stmt = select(func.count()).where(Favorite.user_id == user_id)
    count_result = await db_session.execute(count_stmt)
    total = count_result.scalar_one()

    # 获取收藏列表 - 联表查询 join() + 收藏时间排序 + 分页
    # 结果得到的是 列表[] 套 Row对象(新闻对象, 收藏时间, 收藏id)
    offset = (page - 1) * page_size
    stmt = select(News, Favorite.created_at.label('favorite_time'), Favorite.id.label('favorite_id')).\
        join(Favorite, News.id == Favorite.news_id).\
        where(Favorite.user_id == user_id).\
        order_by(Favorite.created_at.desc()).\
        offset(offset).limit(page_size)

    result = await db_session.execute(stmt)
    rows = result.all()     # 用 scalars 的话只返回第一个对象 News
    return rows, total


async def clear_favorite(
    db_session: AsyncSession,
    user_id: int
):
    stmt = delete(Favorite).where(Favorite.user_id == user_id)
    result = await db_session.execute(stmt)
    await db_session.commit()

    return result.rowcount or 0
            
    
