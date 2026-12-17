"""SQLAlchemy 共享基类与通用时间戳 Mixin"""

from datetime import datetime

from sqlalchemy import DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """全局唯一 ORM 基类，确保所有表共享同一份 metadata"""


class TimestampMixin:
    """通用创建/更新时间字段"""

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        comment='创建时间',
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        comment='更新时间',
    )
