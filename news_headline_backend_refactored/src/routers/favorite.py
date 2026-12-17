"""收藏模块路由"""

from fastapi import APIRouter, Query

from core.dependencies import CurrentUser, DbSession
from schemas.common import ApiResponse, PageData
from schemas.favorite import (
    FavoriteAddRequest,
    FavoriteCheckResponse,
    FavoriteNewsItemResponse,
    FavoriteRecordResponse,
)
from services import favorite as favorite_service

router = APIRouter(prefix='/api/favorite', tags=['favorite'])


@router.get('/check', response_model=ApiResponse[FavoriteCheckResponse], summary='检查新闻收藏状态')
async def check_favorite(
    current_user: CurrentUser,
    db: DbSession,
    news_id: int = Query(..., alias='newsId'),
):
    data = await favorite_service.check_favorite(db, current_user.id, news_id)
    return ApiResponse(message='获取收藏状态成功', data=data)


@router.post('/add', response_model=ApiResponse[FavoriteRecordResponse], summary='添加收藏')
async def add_favorite(
    payload: FavoriteAddRequest,
    current_user: CurrentUser,
    db: DbSession,
):
    data = await favorite_service.add_favorite(db, current_user.id, payload.news_id)
    return ApiResponse(message='收藏成功', data=data)


@router.delete('/remove', response_model=ApiResponse[None], summary='取消收藏')
async def remove_favorite(
    current_user: CurrentUser,
    db: DbSession,
    news_id: int = Query(..., alias='newsId'),
):
    await favorite_service.remove_favorite(db, current_user.id, news_id)
    return ApiResponse(message='取消收藏成功')


@router.get('/list', response_model=ApiResponse[PageData[FavoriteNewsItemResponse]], summary='获取收藏列表')
async def get_favorite_list(
    current_user: CurrentUser,
    db: DbSession,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100, alias='pageSize'),
):
    data = await favorite_service.get_favorite_list(db, current_user.id, page=page, page_size=page_size)
    return ApiResponse(message='获取收藏列表成功', data=data)


@router.delete('/clear', response_model=ApiResponse[None], summary='清空收藏')
async def clear_favorite(
    current_user: CurrentUser,
    db: DbSession,
):
    count = await favorite_service.clear_favorites(db, current_user.id)
    return ApiResponse(message=f'清空了{count}条收藏记录')
