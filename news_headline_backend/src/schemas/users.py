from typing import Optional

from pydantic import BaseModel, ConfigDict, Field



class UserRequest(BaseModel):
    username: str
    password: str


class UserInfoBase(BaseModel):
    """
    用户信息基础数据模型
    """
    nickname: Optional[str] = Field(None, max_length=50, description='昵称')
    avatar: Optional[str] = Field(None, max_length=255, description='头像URL')
    gender: Optional[str] = Field(None, max_length=10, description='性别')
    bio: Optional[str] = Field(None, max_length=500, description='个人简介')


class UserInfoResponse(UserInfoBase):
    id: int
    username: str

    model_config = ConfigDict(
        from_attributes=True    # 允许从 ORM 对象属性中取值
    )


# data 数据模型
class UserAuthResponse(BaseModel):
    token: str
    user_info: UserInfoResponse = Field(..., alias='userInfo')

    model_config = ConfigDict(
        populate_by_name=True,  # 使用字段别名, alias / 字段名兼容
        from_attributes=True    # 允许从 ORM 对象属性中取值
    )

# 响应包装模型: {code, message, data}
# class ApiResponse(BaseModel):
#     code: int = 200
#     message: str = 'success'
#     data: Optional[UserAuthResponse] = None


class UserUpdateRequest(BaseModel):
    nickname: str  | None = None
    avatar: str  | None = None
    gender: str  | None = None
    bio: str  | None = None
    phone: str  | None = None


class UserUpdatePasswordRequest(BaseModel):
    old_password: str = Field(..., alias='oldPassword', description='旧密码')
    new_password: str = Field(..., min_length=6, alias='newPassword', description='新密码')
