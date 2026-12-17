"""用户相关请求 / 响应模型"""

from typing import Literal

from pydantic import Field

from schemas.common import CamelModel


class UserAuthRequest(CamelModel):
    username: str = Field(..., min_length=1, max_length=50, description='用户名')
    password: str = Field(..., min_length=1, max_length=128, description='密码')


class UserInfoResponse(CamelModel):
    id: int
    username: str
    nickname: str | None = None
    avatar: str | None = None
    gender: str | None = None
    bio: str | None = None


class UserAuthResponse(CamelModel):
    token: str
    user_info: UserInfoResponse


class UserUpdateRequest(CamelModel):
    nickname: str | None = Field(None, max_length=50, description='昵称')
    avatar: str | None = Field(None, max_length=255, description='头像URL')
    gender: Literal['male', 'female', 'unknown'] | None = Field(None, description='性别')
    bio: str | None = Field(None, max_length=500, description='个人简介')
    phone: str | None = Field(None, max_length=20, description='手机号')


class UserUpdatePasswordRequest(CamelModel):
    old_password: str = Field(..., description='旧密码')
    new_password: str = Field(..., min_length=6, max_length=128, description='新密码')
