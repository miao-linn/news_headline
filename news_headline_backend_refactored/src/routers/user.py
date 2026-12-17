"""用户模块路由"""

from fastapi import APIRouter

from core.dependencies import CurrentUser, DbSession
from schemas.common import ApiResponse
from schemas.user import (
    UserAuthRequest,
    UserAuthResponse,
    UserInfoResponse,
    UserUpdatePasswordRequest,
    UserUpdateRequest,
)
from services import user as user_service

router = APIRouter(prefix='/api/user', tags=['users'])


@router.post('/register', response_model=ApiResponse[UserAuthResponse], summary='用户注册')
async def register(
    payload: UserAuthRequest,
    db: DbSession,
):
    data = await user_service.register(db, payload)
    return ApiResponse(message='注册成功', data=data)


@router.post('/login', response_model=ApiResponse[UserAuthResponse], summary='用户登录')
async def login(
    payload: UserAuthRequest,
    db: DbSession,
):
    data = await user_service.login(db, payload)
    return ApiResponse(message='登录成功', data=data)


@router.get('/info', response_model=ApiResponse[UserInfoResponse], summary='获取当前用户信息')
async def get_user_info(
    current_user: CurrentUser,
):
    return ApiResponse(
        message='获取用户信息成功',
        data=UserInfoResponse.model_validate(current_user),
    )


@router.put('/update', response_model=ApiResponse[UserInfoResponse], summary='更新用户信息')
async def update_user_info(
    payload: UserUpdateRequest,
    current_user: CurrentUser,
    db: DbSession,
):
    data = await user_service.update_profile(db, current_user, payload)
    return ApiResponse(message='更新用户信息成功', data=data)


@router.put('/password', response_model=ApiResponse[None], summary='修改密码')
async def update_password(
    payload: UserUpdatePasswordRequest,
    current_user: CurrentUser,
    db: DbSession,
):
    await user_service.update_password(db, current_user, payload)
    return ApiResponse(message='修改密码成功')
