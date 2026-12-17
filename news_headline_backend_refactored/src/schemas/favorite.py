"""收藏相关请求 / 响应模型"""

from datetime import datetime

from schemas.common import CamelModel
from schemas.news import NewsItemBase


class FavoriteCheckResponse(CamelModel):
    is_favorite: bool


class FavoriteAddRequest(CamelModel):
    news_id: int


class FavoriteRecordResponse(CamelModel):
    id: int
    user_id: int
    news_id: int
    created_at: datetime


class FavoriteNewsItemResponse(NewsItemBase):
    favorite_id: int
    favorite_time: datetime
