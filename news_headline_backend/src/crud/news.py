from sqlalchemy import CursorResult, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from models.news import Category, News


async def get_categories(
    db_session: AsyncSession,
    skip: int=0,
    limit: int=100
):
    stmt = select(Category).offset(skip).limit(limit)
    result = await db_session.execute(stmt)
    # await db_session.commit()
    return result.scalars().all()


async def get_news_list(
    db_session: AsyncSession,
    category_id: int,
    skip: int = 0,
    limit: int = 10,
):
    stmt = select(News).where(News.category_id == category_id).offset(skip).limit(limit)
    result = await db_session.execute(stmt)
    # await db_session.commit()
    return result.scalars().all()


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
    stmt = select(News).where(News.id == news_id)
    result = await db_session.execute(stmt)
    # await db_session.commit()
    return result.scalar_one_or_none()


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
    return [{
        "id": news_detail.id,
        "title": news_detail.title,
        "image": news_detail.image,
        "content": news_detail.content,
        "author": news_detail.author,
        "publishTime": news_detail.publish_time,
        "categoryId": news_detail.category_id,
        "views": news_detail.views
    } for news_detail in related_news]