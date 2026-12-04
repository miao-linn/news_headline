# 新闻缓存的 读取 和 写入
# key - value
from typing import Any, Optional

from config.cache_config import get_json_cache, set_cache

CATEGORIES_KEY = 'news:categories'
NEWS_LIST_PREFIX = 'news_list:'
NEWS_DETAIL_PREFIX = 'news:detail:'
RELATED_NEWS_PREFIX = 'news:related:'


# 获取新闻分类缓存
async def get_cached_categories():
    return await get_json_cache(CATEGORIES_KEY)


# 写入新闻分类缓存
# 分类、配置: 7200; 列表: 600; 详情: 1800; 验证码: 120
# 也可以避免所有的 key 同时过期, 缓存雪崩
async def set_cache_categories(data: list[dict[str, Any]], expire: int = 7200):
    return await set_cache(CATEGORIES_KEY, data, expire)


# 写入缓存-新闻列表 key = news_list:category_id:页码:每页数量
async def set_cache_news_list(category_id: Optional[int], page: int, page_size: int, news_list: list[dict[str, Any]], expire: int = 1800):
    category_part = category_id if category_id is not None else "all"
    key = f'{NEWS_LIST_PREFIX}{category_part}:{page}:{page_size}'
    return await set_cache(key, news_list, expire)


# 读取缓存-新闻列表
async def get_cache_news_list(category_id: Optional[int], page: int, page_size: int):
    category_part = category_id if category_id is not None else "all"
    key = f'{NEWS_LIST_PREFIX}{category_part}:{page}:{page_size}'
    return await get_json_cache(key)


# 读取缓存-新闻详情
async def get_cache_news_detail(news_id: int):
    key = f'{NEWS_DETAIL_PREFIX}{news_id}'
    return await get_json_cache(key)


# 写入缓存-新闻详情
async def set_cache_news_detail(news_id: int, news_detail: dict[str, Any], expire: int = 1800):
    key = f'{NEWS_DETAIL_PREFIX}{news_id}'
    return await set_cache(key, news_detail, expire)


# 读取缓存-相关新闻
async def get_cache_related_news(news_id: int, category_id: int):
    key = f'{RELATED_NEWS_PREFIX}{news_id}:{category_id}'
    return await get_json_cache(key)


# 写入缓存-相关新闻
async def set_cache_related_news(news_id: int, category_id: int, related_news: list[dict[str, Any]], expire: int = 1800):
    key = f'{RELATED_NEWS_PREFIX}{news_id}:{category_id}'
    return await set_cache(key, related_news, expire)