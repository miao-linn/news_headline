from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_conf import get_db_session
from models.users import User
from schemas.favorite import FavoriteCheckResponse, FavoriteAddRequest, FavoriteListResponse, FavoriteNewsItemResponse
from utils.auth import get_current_user
from utils.response import success_response
from crud import favorite


router = APIRouter(prefix='/api/favorite', tags=['favorite'])


@router.get('/check')
async def check_favorite(
    news_id: int = Query(..., alias='newsId'),
    user: User = Depends(get_current_user),
    db_session: AsyncSession = Depends(get_db_session)
):
    is_favorite = await favorite.is_news_favorited(db_session, news_id, user.id)
    return success_response(message="获取收藏状态成功", data=FavoriteCheckResponse(isFavorite=is_favorite))


@router.post('/add')
async def add_favorite(
    data: FavoriteAddRequest,
    user: User = Depends(get_current_user),
    db_session: AsyncSession = Depends(get_db_session)
):
    result = await favorite.add_news_favorite(db_session, user.id, data.news_id)
    return success_response(message="收藏成功", data=result)


@router.delete('/remove')
async def remove_favorite(
    news_id: int = Query(..., alias='newsId'),
    user: User = Depends(get_current_user),
    db_session: AsyncSession = Depends(get_db_session)
):
    result = await favorite.remove_news_favorite(db_session, user.id, news_id)
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="取消收藏失败")
    return success_response(message="取消收藏成功")


@router.get('/list')
async def get_favorite_list(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100, alias='pageSize'),
    user: User = Depends(get_current_user),
    db_session: AsyncSession = Depends(get_db_session)
):
    rows, total = await favorite.get_favorite_list(db_session, user.id, page, page_size)
    # favorite_list = [{
    #     **news.__dict__,
    #     'favorite_time': favorite_time,
    #     'favorite_id': favorite_id
    # } for news, favorite_time, favorite_id in rows]

    favorite_list = [
        FavoriteNewsItemResponse.model_validate({
            **news.__dict__,
            'favorite_time': favorite_time,
            'favorite_id': favorite_id
        })
        for news, favorite_time, favorite_id in rows
    ]
    has_more = total > page * page_size

    data = FavoriteListResponse(
        list=favorite_list,
        total=total,
        hasMore=has_more
    )
    return success_response(message="获取收藏列表成功", data=data)


@router.delete('/clear')
async def clear_favorite(
    user: User = Depends(get_current_user),
    db_session: AsyncSession = Depends(get_db_session)
):
    count = await favorite.clear_favorite(db_session, user.id)
    return success_response(message=f"清空了{count}条收藏记录")