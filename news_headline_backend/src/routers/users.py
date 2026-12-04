from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
# from schemas.users import ApiResponse, UserAuthResponse, UserInfoResponse, UserRequest
from models.users import User
from schemas.users import UserAuthResponse, UserUpdatePasswordRequest, UserInfoResponse, UserRequest, UserUpdateRequest

from config.db_conf import get_db_session
from crud import users
from utils.response import success_response
from utils.auth import get_current_user


router = APIRouter(prefix='/api/user', tags=['users'])


# @router.post('/register', response_model=ApiResponse, summary='用户注册')
@router.post('/register')
async def register(
    user_data: UserRequest,
    db_session: AsyncSession = Depends(get_db_session)
    # ) -> ApiResponse:  # response_model 写法需要标注返回类型
):
    """
    register: 注册
    :param user_data: 用户数据
    :return: 
    """

    existing_user = await users.get_user_by_username(db_session,user_data.username)

    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="用户已存在")

    user = await users.create_user(db_session, user_data)

    token = await users.create_token(db_session, user.id)

    # return {
    #     "code": 200,
    #     "message": "注册成功",
    #     "data": {
    #         "token": token,
    #         "userInfo": {
    #             "id": user.id,
    #             "username": user.username,
    #             "bio": user.bio,
    #             "avatar": user.avatar
    #         }
    #     }
    # }
    
    # 从数据库查询orm对象，转pydantic需要许可证model-config，执行许可证model-validate，成功转换，在把数据用JSONtrsponse转化成前端能看懂的字符串
    response_data = UserAuthResponse(token=token, userInfo=UserInfoResponse.model_validate(user))
    return success_response(message="注册成功", data=response_data)

    # 返回包装模型, 由 response_model 校验 + 序列化 (user_info → userInfo)
    # return ApiResponse(
    #     message="注册成功",
    #     data=UserAuthResponse(token=token, userInfo=UserInfoResponse.model_validate(user))
    # )


@router.post('/login')
async def login(user_data: UserRequest,
                db_session: AsyncSession = Depends(get_db_session)):
    # 登录逻辑: 验证用户是否存在 → 验证密码 → 生成token →响应结果
    user = await users.authenticate_user(db_session, user_data.username, user_data.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误")

    token = await users.create_token(db_session, user.id)

    response_data = UserAuthResponse(token=token, userInfo=UserInfoResponse.model_validate(user))
    return success_response(message="登录成功", data=response_data)


# 交互式文档得不到 http 请求头里的 token
@router.get('/info')
async def get_user_info(user: User = Depends(get_current_user)):
    return success_response(message="获取用户信息成功", data=UserInfoResponse.model_validate(user))


@router.put('/update')
async def update_user_info(user_data: UserUpdateRequest,
                           user: User = Depends(get_current_user),      # 验证登录
                           db_session: AsyncSession = Depends(get_db_session)):
    await users.update_user_info(db_session, user.username, user_data)
    
    return success_response(message="更新用户信息成功", data=UserInfoResponse.model_validate(user))


@router.put('/password')
async def update_password(password_data: UserUpdatePasswordRequest,
                          user: User = Depends(get_current_user),       # 验证登录
                          db_session: AsyncSession = Depends(get_db_session)):
    is_pwd_update = await users.update_password(db_session, user, password_data)
    if not is_pwd_update:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="修改密码失败")
    return success_response(message="修改密码成功")