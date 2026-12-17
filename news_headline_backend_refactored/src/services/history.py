"""浏览历史业务逻辑层"""

from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession

from core.exceptions import AppException
from crud import history as history_crud
from schemas.common import PageData
from schemas.history import HistoryNewsItemResponse, HistoryRecordResponse


async def add_history(
    db: AsyncSession,
    user_id: int,
    news_id: int,
) -> HistoryRecordResponse:
    record = await history_crud.upsert_history(db, user_id, news_id)
    return HistoryRecordResponse.model_validate(record)


async def get_history_list(
    db: AsyncSession,
    user_id: int,
    page: int = 1,
    page_size: int = 10,
) -> PageData[HistoryNewsItemResponse]:
    offset = (page - 1) * page_size
    rows, total = await history_crud.get_history_list(db, user_id, skip=offset, limit=page_size)

    items = [
        HistoryNewsItemResponse(
            id=news.id,
            title=news.title,
            description=news.description,
            image=news.image,
            author=news.author,
            category_id=news.category_id,
            views=news.views,
            publish_time=news.publish_time,
            history_id=history_id,
            view_time=view_time,
        )
        for news, view_time, history_id in rows
    ]

    return PageData[HistoryNewsItemResponse](
        list=items,
        total=total,
        has_more=(offset + len(items)) < total,
    )


async def delete_history(db: AsyncSession, user_id: int, news_id: int) -> None:
    deleted = await history_crud.delete_history(db, user_id, news_id)
    if not deleted:
        raise AppException(status.HTTP_404_NOT_FOUND, '历史记录不存在')


async def clear_history(db: AsyncSession, user_id: int) -> int:
    return await history_crud.clear_history(db, user_id)
