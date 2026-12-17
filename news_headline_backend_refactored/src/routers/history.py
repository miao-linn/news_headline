"""浏览历史模块路由"""

from fastapi import APIRouter, Query

from core.dependencies import CurrentUser, DbSession
from schemas.common import ApiResponse, PageData
from schemas.history import (
    HistoryAddRequest,
    HistoryNewsItemResponse,
    HistoryRecordResponse,
)
from services import history as history_service

router = APIRouter(prefix='/api/history', tags=['history'])


@router.post('/add', response_model=ApiResponse[HistoryRecordResponse], summary='添加浏览记录')
async def add_history(
    payload: HistoryAddRequest,
    current_user: CurrentUser,
    db: DbSession,
):
    data = await history_service.add_history(db, current_user.id, payload.news_id)
    return ApiResponse(message='添加成功', data=data)


@router.get('/list', response_model=ApiResponse[PageData[HistoryNewsItemResponse]], summary='获取浏览历史列表')
async def get_history_list(
    current_user: CurrentUser,
    db: DbSession,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100, alias='pageSize'),
):
    data = await history_service.get_history_list(db, current_user.id, page=page, page_size=page_size)
    return ApiResponse(message='获取浏览历史成功', data=data)


@router.delete('/delete/{news_id}', response_model=ApiResponse[None], summary='删除单条浏览历史')
async def delete_history(
    news_id: int,
    current_user: CurrentUser,
    db: DbSession,
):
    await history_service.delete_history(db, current_user.id, news_id)
    return ApiResponse(message='删除成功')


@router.delete('/clear', response_model=ApiResponse[None], summary='清空浏览历史')
async def clear_history(
    current_user: CurrentUser,
    db: DbSession,
):
    await history_service.clear_history(db, current_user.id)
    return ApiResponse(message='清空成功')
