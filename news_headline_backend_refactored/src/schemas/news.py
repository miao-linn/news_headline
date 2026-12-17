"""新闻相关请求 / 响应模型"""

from datetime import datetime

from schemas.common import CamelModel


class CategoryResponse(CamelModel):
    id: int
    name: str
    sort_order: int = 0


class NewsItemBase(CamelModel):
    id: int
    title: str
    description: str | None = None
    image: str | None = None
    author: str | None = None
    category_id: int
    views: int
    publish_time: datetime | None = None


class RelatedNewsItemResponse(CamelModel):
    id: int
    title: str
    image: str | None = None
    content: str
    author: str | None = None
    publish_time: datetime | None = None
    category_id: int
    views: int


class NewsDetailResponse(RelatedNewsItemResponse):
    related_news: list[RelatedNewsItemResponse] = []
