"""浏览历史数据访问层（纯数据库操作）"""

from collections.abc import Sequence
from datetime import datetime

from sqlalchemy import Row, delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from models.history import History
from models.news import News


async def upsert_history(db: AsyncSession, user_id: int, news_id: int) -> History:
    stmt = select(History).where(History.user_id == user_id, History.news_id == news_id)
    existing = (await db.execute(stmt)).scalar_one_or_none()

    if existing:
        existing.view_time = datetime.now()
        await db.commit()
        await db.refresh(existing)
        return existing

    history = History(user_id=user_id, news_id=news_id)
    db.add(history)
    await db.commit()
    await db.refresh(history)
    return history


async def get_history_list(
    db: AsyncSession,
    user_id: int,
    skip: int = 0,
    limit: int = 10,
) -> tuple[Sequence[Row[tuple[News, datetime, int]]], int]:
    count_stmt = select(func.count(History.id)).where(History.user_id == user_id)
    total = (await db.execute(count_stmt)).scalar_one()

    stmt = (
        select(
            News,
            History.view_time.label('view_time'),
            History.id.label('history_id'),
        )
        .join(History, History.news_id == News.id)
        .where(History.user_id == user_id)
        .order_by(History.view_time.desc())
        .offset(skip)
        .limit(limit)
    )
    rows = (await db.execute(stmt)).all()
    return rows, total


async def delete_history(db: AsyncSession, user_id: int, news_id: int) -> bool:
    stmt = delete(History).where(History.user_id == user_id, History.news_id == news_id)
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount > 0


async def clear_history(db: AsyncSession, user_id: int) -> int:
    stmt = delete(History).where(History.user_id == user_id)
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount or 0
