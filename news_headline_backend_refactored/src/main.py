"""FastAPI 应用入口"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from core.config import settings
from core.database import async_engine
from core.exceptions import register_exception_handlers
from core.redis import redis_client
from routers import api_router


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """应用生命周期管理：退出时优雅释放数据库连接池与 Redis 连接"""
    yield
    await redis_client.aclose()
    await async_engine.dispose()


def create_app() -> FastAPI:
    application = FastAPI(
        title=settings.app_title,
        version=settings.app_version,
        lifespan=lifespan,
    )

    register_exception_handlers(application)

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=['*'],
        allow_headers=['*'],
    )

    @application.get('/', tags=['health'], summary='健康检查')
    async def root() -> dict[str, str]:
        return {'message': 'News Headline API is running'}

    application.include_router(api_router)
    return application


app = create_app()
