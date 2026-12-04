from fastapi.encoders import jsonable_encoder
from schemas.base import NewsItemBase
from sqlalchemy import CursorResult, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from cache.news_cache import get_cache_news_detail, get_cache_related_news, get_cached_categories, get_cache_news_list, set_cache_categories, set_cache_news_detail, set_cache_news_list, set_cache_related_news
from models.news import Category, News


async def get_categories(
    db_session: AsyncSession,
    skip: int=0,
    limit: int=100
):
    # 先尝试从缓存获取数据
    cached_categories = await get_cached_categories()
    if cached_categories:
        return cached_categories

    # 查询新闻分类
    stmt = select(Category).offset(skip).limit(limit)
    result = await db_session.execute(stmt)
    # await db_session.commit()
    categories = result.scalars().all()

    # 写入缓存
    if categories:
        categories = jsonable_encoder(categories)
        await set_cache_categories(categories)

    # 返回数据
    return categories


async def get_news_list(
    db_session: AsyncSession,
    category_id: int,
    skip: int = 0,
    limit: int = 10,
):
    # 先尝试从缓存获取数据
    page = skip // limit + 1
    cached_news_list = await get_cache_news_list(category_id, page, limit)
    if cached_news_list:
        return cached_news_list
        # return [News(**item) for item in cached_news_list]

    stmt = select(News).where(News.category_id == category_id).offset(skip).limit(limit)
    result = await db_session.execute(stmt)
    # await db_session.commit()
    news_list = result.scalars().all()

    # 写入缓存
    if news_list:
        # news_list = jsonable_encoder(news_list)
        # return news_list
        news_data = [
            # by_alias=False 不使用别名, 因为 redis 数据是给后端用的
            NewsItemBase.model_validate(item).model_dump(mode="json", by_alias=False)
            for item in news_list
        ]
        await set_cache_news_list(category_id, page, limit, news_data)

    return news_list


async def get_news_count(
    db_session: AsyncSession,
    category_id: int,
):
    stmt = select(func.count(News.id)).where(News.category_id == category_id)
    result = await db_session.execute(stmt)
    # await db_session.commit()
    return result.scalar_one()  # 必须恰好 1 个结果


async def get_news_detail(
    db_session: AsyncSession,
    news_id: int,
):
    cache_detail = await get_cache_news_detail(news_id)
    if cache_detail:
        return cache_detail
    
    stmt = select(News).where(News.id == news_id)
    result = await db_session.execute(stmt)
    # await db_session.commit()
    news_detail = result.scalar_one_or_none()

    if news_detail:
        news_detail = jsonable_encoder(news_detail)
        await set_cache_news_detail(news_id, news_detail)

    return news_detail


async def increase_news_views(
    db_session: AsyncSession,
    news_id: int,
):
    # stmt = select(News).where(News.id == news_id)
    # result = await db_session.execute(stmt)
    # news = result.scalar_one_or_none()
    # if not news:
    #     return
    # news.views += 1
    # await db_session.commit()
    stmt = update(News).where(News.id == news_id).values(views=News.views + 1)  # 数据库层面原子自增，并发安全
  
    result = await db_session.execute(stmt)
    await db_session.commit()
    return result.rowcount > 0  # 返回是否命中并更新了数据


async def get_related_news(
    db_session: AsyncSession,
    news_id: int,
    category_id: int,
    limit: int = 5
):
    cache_related_news = await get_cache_related_news(news_id, category_id)
    if cache_related_news:
        return cache_related_news
    
    stmt = select(News).where(
        News.category_id == category_id,
        News.id != news_id
    ).order_by(
        News.views.desc(),
        News.publish_time.desc()
    ).limit(limit)

    result = await db_session.execute(stmt)
    
    # return result.scalars().all()
    related_news = result.scalars().all()

    related_news_list = [{
        "id": news_detail.id,
        "title": news_detail.title,
        "image": news_detail.image,
        "content": news_detail.content,
        "author": news_detail.author,
        "publishTime": news_detail.publish_time,
        "categoryId": news_detail.category_id,
        "views": news_detail.views
    } for news_detail in related_news]

    if related_news_list:
        await set_cache_related_news(news_id, category_id, related_news_list)

    return related_news_list