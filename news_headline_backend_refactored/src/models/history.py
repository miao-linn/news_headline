"""浏览历史表 ORM 模型"""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, Integer
from sqlalchemy.orm import Mapped, mapped_column

from models.base import Base


class History(Base):
    __tablename__ = 'history'
    __table_args__ = (
        Index('fk_history_user_idx', 'user_id'),
        Index('fk_history_news_idx', 'news_id'),
        Index('idx_view_time', 'view_time'),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment='历史ID')
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('user.id'),
        nullable=False,
        comment='用户ID',
    )
    news_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('news.id'),
        nullable=False,
        comment='新闻ID',
    )
    view_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        nullable=False,
        comment='浏览时间',
    )

    def __repr__(self) -> str:
        return f"<History(id={self.id}, user_id={self.user_id}, news_id={self.news_id})>"
