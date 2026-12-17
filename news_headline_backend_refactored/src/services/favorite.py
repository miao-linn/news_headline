"""收藏业务逻辑层"""

from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession

from core.exceptions import AppException
from crud import favorite as favorite_crud
from schemas.common import PageData
from schemas.favorite import (
    FavoriteCheckResponse,
    FavoriteNewsItemResponse,
    FavoriteRecordResponse,
)


async def check_favorite(
    db: AsyncSession,
    user_id: int,
    news_id: int,
) -> FavoriteCheckResponse:
    favorited = await favorite_crud.is_news_favorited(db, user_id, news_id)
    return FavoriteCheckResponse(is_favorite=favorited)


async def add_favorite(
    db: AsyncSession,
    user_id: int,
    news_id: int,
) -> FavoriteRecordResponse:
    record = await favorite_crud.add_favorite(db, user_id, news_id)
    return FavoriteRecordResponse.model_validate(record)


async def remove_favorite(db: AsyncSession, user_id: int, news_id: int) -> None:
    removed = await favorite_crud.remove_favorite(db, user_id, news_id)
    if not removed:
        raise AppException(status.HTTP_404_NOT_FOUND, '取消收藏失败')


async def get_favorite_list(
    db: AsyncSession,
    user_id: int,
    page: int = 1,
    page_size: int = 10,
) -> PageData[FavoriteNewsItemResponse]:
    offset = (page - 1) * page_size
    rows, total = await favorite_crud.get_favorite_list(db, user_id, skip=offset, limit=page_size)

    items = [
        FavoriteNewsItemResponse(
            id=news.id,
            title=news.title,
            description=news.description,
            image=news.image,
            author=news.author,
            category_id=news.category_id,
            views=news.views,
            publish_time=news.publish_time,
            favorite_id=favorite_id,
            favorite_time=favorite_time,
        )
        for news, favorite_time, favorite_id in rows
    ]

    return PageData[FavoriteNewsItemResponse](
        list=items,
        total=total,
        has_more=(offset + len(items)) < total,
    )


async def clear_favorites(db: AsyncSession, user_id: int) -> int:
    return await favorite_crud.clear_favorites(db, user_id)
