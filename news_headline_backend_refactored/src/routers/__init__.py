"""统一导出所有业务路由"""

from fastapi import APIRouter

from routers import favorite, history, news, user

api_router = APIRouter()
api_router.include_router(news.router)
api_router.include_router(user.router)
api_router.include_router(favorite.router)
api_router.include_router(history.router)

__all__ = ['api_router']
