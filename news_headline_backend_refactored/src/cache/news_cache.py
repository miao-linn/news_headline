"""新闻模块 Redis 缓存读写封装"""

from typing import Any

from core.redis import get_json_cache, set_cache

CATEGORIES_KEY = 'news:categories'
NEWS_LIST_PREFIX = 'news:list:'
NEWS_DETAIL_PREFIX = 'news:detail:'
RELATED_NEWS_PREFIX = 'news:related:'

TTL_CATEGORIES = 7200  # 2 小时
TTL_NEWS_LIST = 600    # 10 分钟
TTL_NEWS_DETAIL = 1800 # 30 分钟
TTL_RELATED_NEWS = 1800


async def get_cached_categories() -> list[dict[str, Any]] | None:
    return await get_json_cache(CATEGORIES_KEY)


async def set_cached_categories(data: list[dict[str, Any]], expire: int = TTL_CATEGORIES) -> bool:
    return await set_cache(CATEGORIES_KEY, data, expire)


async def get_cached_news_list(
    category_id: int | None,
    page: int,
    page_size: int,
) -> list[dict[str, Any]] | None:
    category_part = category_id if category_id is not None else 'all'
    key = f'{NEWS_LIST_PREFIX}{category_part}:{page}:{page_size}'
    return await get_json_cache(key)


async def set_cached_news_list(
    category_id: int | None,
    page: int,
    page_size: int,
    data: list[dict[str, Any]],
    expire: int = TTL_NEWS_LIST,
) -> bool:
    category_part = category_id if category_id is not None else 'all'
    key = f'{NEWS_LIST_PREFIX}{category_part}:{page}:{page_size}'
    return await set_cache(key, data, expire)


async def get_cached_news_detail(news_id: int) -> dict[str, Any] | None:
    return await get_json_cache(f'{NEWS_DETAIL_PREFIX}{news_id}')


async def set_cached_news_detail(
    news_id: int,
    data: dict[str, Any],
    expire: int = TTL_NEWS_DETAIL,
) -> bool:
    return await set_cache(f'{NEWS_DETAIL_PREFIX}{news_id}', data, expire)


async def get_cached_related_news(news_id: int, category_id: int) -> list[dict[str, Any]] | None:
    return await get_json_cache(f'{RELATED_NEWS_PREFIX}{news_id}:{category_id}')


async def set_cached_related_news(
    news_id: int,
    category_id: int,
    data: list[dict[str, Any]],
    expire: int = TTL_RELATED_NEWS,
) -> bool:
    return await set_cache(f'{RELATED_NEWS_PREFIX}{news_id}:{category_id}', data, expire)
