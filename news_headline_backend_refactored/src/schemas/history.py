"""浏览历史相关请求 / 响应模型"""

from datetime import datetime

from schemas.common import CamelModel
from schemas.news import NewsItemBase


class HistoryAddRequest(CamelModel):
    news_id: int


class HistoryRecordResponse(CamelModel):
    id: int
    user_id: int
    news_id: int
    view_time: datetime


class HistoryNewsItemResponse(NewsItemBase):
    history_id: int
    view_time: datetime
