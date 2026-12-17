"""收藏数据访问层（纯数据库操作）"""

from collections.abc import Sequence
from datetime import datetime

from sqlalchemy import Row, delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from models.favorite import Favorite
from models.news import News


async def is_news_favorited(db: AsyncSession, user_id: int, news_id: int) -> bool:
    stmt = select(Favorite.id).where(Favorite.user_id == user_id, Favorite.news_id == news_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none() is not None


async def add_favorite(db: AsyncSession, user_id: int, news_id: int) -> Favorite:
    favorite = Favorite(user_id=user_id, news_id=news_id)
    db.add(favorite)
    await db.commit()
    await db.refresh(favorite)
    return favorite


async def remove_favorite(db: AsyncSession, user_id: int, news_id: int) -> bool:
    stmt = delete(Favorite).where(Favorite.user_id == user_id, Favorite.news_id == news_id)
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount > 0


async def get_favorite_list(
    db: AsyncSession,
    user_id: int,
    skip: int = 0,
    limit: int = 10,
) -> tuple[Sequence[Row[tuple[News, datetime, int]]], int]:
    count_stmt = select(func.count(Favorite.id)).where(Favorite.user_id == user_id)
    total = (await db.execute(count_stmt)).scalar_one()

    stmt = (
        select(
            News,
            Favorite.created_at.label('favorite_time'),
            Favorite.id.label('favorite_id'),
        )
        .join(Favorite, News.id == Favorite.news_id)
        .where(Favorite.user_id == user_id)
        .order_by(Favorite.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    rows = (await db.execute(stmt)).all()
    return rows, total


async def clear_favorites(db: AsyncSession, user_id: int) -> int:
    stmt = delete(Favorite).where(Favorite.user_id == user_id)
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount or 0
