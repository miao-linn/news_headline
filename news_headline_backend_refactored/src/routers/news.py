"""新闻模块路由"""

from fastapi import APIRouter, Query

from core.dependencies import DbSession
from schemas.common import ApiResponse, PageData
from schemas.news import CategoryResponse, NewsDetailResponse, NewsItemBase
from services import news as news_service

router = APIRouter(prefix='/api/news', tags=['news'])


@router.get('/categories', response_model=ApiResponse[list[CategoryResponse]], summary='获取新闻分类')
async def get_categories(
    db: DbSession,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
):
    data = await news_service.get_categories(db, skip=skip, limit=limit)
    return ApiResponse(message='获取新闻分类成功', data=data)


@router.get('/list', response_model=ApiResponse[PageData[NewsItemBase]], summary='获取新闻列表')
async def get_news_list(
    db: DbSession,
    category_id: int = Query(..., alias='categoryId'),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100, alias='pageSize'),
):
    data = await news_service.get_news_list(db, category_id, page=page, page_size=page_size)
    return ApiResponse(message='获取新闻列表成功', data=data)


@router.get('/detail', response_model=ApiResponse[NewsDetailResponse], summary='获取新闻详情')
async def get_news_detail(
    db: DbSession,
    news_id: int = Query(..., alias='id'),
):
    data = await news_service.get_news_detail(db, news_id)
    return ApiResponse(message='获取新闻详情成功', data=data)
