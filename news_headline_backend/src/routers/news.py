from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_conf import get_db_session
from crud import news, news_cache


# 创建 APIRouter 实例
# prefix 路由器前缀, tags 分组
router = APIRouter(prefix='/api/news', tags=['news'])

# 接口实现流程
# 1. 模块化路由 → API 接口规范文档
# 2，定义模型类 → 数据库表（数据库设计文档）
# 3. 在 crud 文件夹里面创建文件，封装操作数据库的方法
# 4，在路由处理函数里面调用 crud 封装好的方法，响应结果


@router.get('/categories')
async def get_categories(
    skip: int=0,
    limit: int=100,
    db_session: AsyncSession = Depends(get_db_session)
):
    """
    get_categories: 获取新闻分类
    :param db_session: 数据库会话
    :param skip: 跳过数量
    :param limit: 每页数量
    :return: 新闻分类列表
    """
    categories = await news_cache.get_categories(db_session, skip, limit)

    return {
        'code': 200,
        'message': '获取新闻分类成功',
        'data': categories
    }

@router.get('/list')
async def get_news_list(
    category_id: int = Query(..., alias='categoryId'),
    page: int = 1,
    page_size: int = Query(10, alias='pageSize', le=100),
    db_session: AsyncSession = Depends(get_db_session)
):
    """
    get_news_list: 获取新闻列表
    :param db_session: 数据库会话
    :param category_id: 分类ID
    :param page: 页码
    :param page_size: 每页数量
    :return: 新闻列表
    """
    offset = (page - 1) * page_size
    news_list = await news_cache.get_news_list(db_session, category_id, offset, page_size)
    total = await news.get_news_count(db_session, category_id)
    has_more = (offset + len(news_list)) < total
    return {
        'code': 200,
        'message': '获取新闻列表成功',
        'data': {
            'list': news_list,
            'total': total,
            'hasMore': has_more
        }
    }


@router.get('/detail')
async def get_news_detail(
    news_id: int = Query(..., alias='id'),
    db_session: AsyncSession = Depends(get_db_session)
):
    """
        get_news_detail: 获取新闻详情
        :param db_session: 数据库会话
        :param news_id: 新闻ID
        :return: 新闻详情
        """
    news_detail = await news.get_news_detail(db_session, news_id)
    if not news_detail:
        raise HTTPException(status_code=404, detail='新闻不存在')

    views_res = await news.increase_news_views(db_session, news_detail.id)
    if not views_res:
        raise HTTPException(status_code=404, detail='新闻不存在')

    related_news = await news.get_related_news(db_session, news_detail.id, news_detail.category_id)

    return {
        'code': 200,
        'message': '获取新闻详情成功',
        'data': {
            "id": news_detail.id,
            "title": news_detail.title,
            "image": news_detail.image,
            "content": news_detail.content,
            "author": news_detail.author,
            "publishTime": news_detail.publish_time,
            "categoryId": news_detail.category_id,
            "views": news_detail.views,
            "relatedNews": related_news
        }
    }