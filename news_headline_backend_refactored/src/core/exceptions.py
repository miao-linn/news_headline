"""自定义业务异常与全局异常处理器注册"""

import logging
import traceback

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from core.config import settings

logger = logging.getLogger(__name__)


class AppException(Exception):
    """业务层统一异常，解耦 Service 层与 FastAPI HTTPException"""

    def __init__(self, status_code: int, message: str, code: int | None = None):
        self.status_code = status_code
        self.code = code if code is not None else status_code
        self.message = message
        super().__init__(message)


async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={
            'code': exc.code,
            'message': exc.message,
            'data': None,
        },
    )


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={
            'code': exc.status_code,
            'message': exc.detail,
            'data': None,
        },
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """将 FastAPI 参数校验 422 统一包装为 {code, message, data}"""
    errors = exc.errors()
    first_msg = errors[0].get('msg', '请求参数校验失败') if errors else '请求参数校验失败'
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={
            'code': status.HTTP_422_UNPROCESSABLE_CONTENT,
            'message': first_msg,
            'data': errors if settings.debug else None,
        },
    )


async def integrity_error_handler(request: Request, exc: IntegrityError) -> JSONResponse:
    """处理数据库唯一约束、外键约束等完整性错误"""
    error_msg = str(exc.orig)

    if 'username_UNIQUE' in error_msg:
        detail = '用户名已存在'
    elif 'phone_UNIQUE' in error_msg:
        detail = '手机号已被占用'
    elif 'user_news_unique' in error_msg:
        detail = '已收藏过该新闻'
    elif 'FOREIGN KEY' in error_msg:
        detail = '关联数据不存在'
    elif 'Duplicate entry' in error_msg:
        detail = '数据已存在，请勿重复提交'
    else:
        detail = '数据约束冲突，请检查输入'

    error_data = None
    if settings.debug:
        error_data = {
            'error_type': 'IntegrityError',
            'error_detail': error_msg,
            'path': str(request.url),
        }

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            'code': status.HTTP_400_BAD_REQUEST,
            'message': detail,
            'data': error_data,
        },
    )


async def sqlalchemy_error_handler(request: Request, exc: SQLAlchemyError) -> JSONResponse:
    logger.exception('SQLAlchemy 数据库异常: %s', request.url)
    error_data = None
    if settings.debug:
        error_data = {
            'error_type': type(exc).__name__,
            'error_detail': str(exc),
            'traceback': traceback.format_exc(),
            'path': str(request.url),
        }

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            'code': status.HTTP_500_INTERNAL_SERVER_ERROR,
            'message': '数据库操作失败，请稍后重试',
            'data': error_data,
        },
    )


async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception('未捕获异常: %s', request.url)
    error_data = None
    if settings.debug:
        error_data = {
            'error_type': type(exc).__name__,
            'error_detail': str(exc),
            'traceback': traceback.format_exc(),
            'path': str(request.url),
        }

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            'code': status.HTTP_500_INTERNAL_SERVER_ERROR,
            'message': '服务器内部错误',
            'data': error_data,
        },
    )


def register_exception_handlers(app: FastAPI) -> None:
    """按从具体到通用的顺序注册全局异常处理器"""
    app.add_exception_handler(AppException, app_exception_handler)
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(IntegrityError, integrity_error_handler)
    app.add_exception_handler(SQLAlchemyError, sqlalchemy_error_handler)
    app.add_exception_handler(Exception, general_exception_handler)
