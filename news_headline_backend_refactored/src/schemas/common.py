"""通用 Schema 基类、统一响应包装与分页模型"""

from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel

T = TypeVar('T')


class CamelModel(BaseModel):
    """自动完成 Python snake_case ↔ JSON camelCase 转换的基础模型"""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )


class ApiResponse(BaseModel, Generic[T]):
    """全局统一响应结构：{code, message, data}"""

    code: int = 200
    message: str = 'success'
    data: T | None = None


class PageData(CamelModel, Generic[T]):
    """通用分页数据结构：{list, total, hasMore}"""

    list: list[T]
    total: int
    has_more: bool
