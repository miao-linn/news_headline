"""新闻业务逻辑层：协调 CRUD 与 Redis 缓存"""

from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession

from cache import news_cache
from core.exceptions import AppException
from crud import news as news_crud
from schemas.common import PageData
from schemas.news import (
    CategoryResponse,
    NewsDetailResponse,
    NewsItemBase,
    RelatedNewsItemResponse,
)


async def get_categories(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 100,
) -> list[CategoryResponse]:
    use_cache = skip == 0 and limit == 100
    if use_cache:
        cached = await news_cache.get_cached_categories()
        if cached is not None:
            return [CategoryResponse.model_validate(item) for item in cached]

    rows = await news_crud.get_categories(db, skip=skip, limit=limit)
    categories = [CategoryResponse.model_validate(row) for row in rows]

    if use_cache and categories:
        await news_cache.set_cached_categories(
            [item.model_dump(mode='json', by_alias=False) for item in categories]
        )

    return categories


async def get_news_list(
    db: AsyncSession,
    category_id: int,
    page: int = 1,
    page_size: int = 10,
) -> PageData[NewsItemBase]:
    offset = (page - 1) * page_size
    total = await news_crud.get_news_count(db, category_id)

    cached = await news_cache.get_cached_news_list(category_id, page, page_size)
    if cached is not None:
        items = [NewsItemBase.model_validate(item) for item in cached]
    else:
        rows = await news_crud.get_news_list(db, category_id, skip=offset, limit=page_size)
        items = [NewsItemBase.model_validate(row) for row in rows]
        if items:
            await news_cache.set_cached_news_list(
                category_id,
                page,
                page_size,
                [item.model_dump(mode='json', by_alias=False) for item in items],
            )

    return PageData[NewsItemBase](
        list=items,
        total=total,
        has_more=(offset + len(items)) < total,
    )


async def _get_related_news(
    db: AsyncSession,
    news_id: int,
    category_id: int,
    limit: int = 5,
) -> list[RelatedNewsItemResponse]:
    cached = await news_cache.get_cached_related_news(news_id, category_id)
    if cached is not None:
        return [RelatedNewsItemResponse.model_validate(item) for item in cached]

    rows = await news_crud.get_related_news(db, news_id, category_id, limit=limit)
    related = [RelatedNewsItemResponse.model_validate(row) for row in rows]
    if related:
        await news_cache.set_cached_related_news(
            news_id,
            category_id,
            [item.model_dump(mode='json', by_alias=False) for item in related],
        )
    return related


async def get_news_detail(db: AsyncSession, news_id: int) -> NewsDetailResponse:
    cached = await news_cache.get_cached_news_detail(news_id)
    if cached is not None:
        detail_base = RelatedNewsItemResponse.model_validate(cached)
    else:
        row = await news_crud.get_news_by_id(db, news_id)
        if not row:
            raise AppException(status.HTTP_404_NOT_FOUND, '新闻不存在')
        detail_base = RelatedNewsItemResponse.model_validate(row)

    updated = await news_crud.increase_news_views(db, news_id)
    if not updated:
        raise AppException(status.HTTP_404_NOT_FOUND, '新闻不存在')

    # 返回最新浏览量并回写缓存
    detail_base = detail_base.model_copy(update={'views': detail_base.views + 1})
    await news_cache.set_cached_news_detail(
        news_id,
        detail_base.model_dump(mode='json', by_alias=False),
    )

    related = await _get_related_news(db, detail_base.id, detail_base.category_id)
    return NewsDetailResponse(
        **detail_base.model_dump(by_alias=False),
        related_news=related,
    )
