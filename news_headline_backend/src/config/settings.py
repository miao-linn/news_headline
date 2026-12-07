"""集中管理所有配置：值优先从 .env 读取，读不到就用代码里的默认值"""

from pathlib import Path
from urllib.parse import quote

from pydantic_settings import BaseSettings, SettingsConfigDict


# 项目根目录：src/config/settings.py → parents[2] 就是 news_headline_backend/
# 用绝对路径，保证从任何目录启动都能找到 .env
BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """所有配置项。字段名对应 .env 里的变量名（大小写不敏感）"""

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / '.env',
        env_file_encoding='utf-8',
        extra='ignore',          # .env 里多出来的变量直接忽略，不报错
    )

    # ---------- 数据库 ----------
    db_host: str = 'localhost'
    db_port: int = 3306
    db_user: str = 'root'
    db_password: str = ''
    db_name: str = 'news_app'

    # ---------- Redis ----------
    redis_host: str = 'localhost'
    redis_port: int = 6379
    redis_db: int = 0

    @property
    def database_url(self) -> str:
        """拼成 SQLAlchemy 的异步连接串"""
        # 密码做 URL 编码：@ : / ? # % 空格等字符在 URL 里有特殊含义，
        # 不编码会把连接串切成错误的 user / host。
        # 用 quote 而不是 quote_plus：后者把空格变成 '+'，SQLAlchemy 不会还原成空格。
        password = quote(self.db_password, safe='')
        return (
            f'mysql+aiomysql://{self.db_user}:{password}'
            f'@{self.db_host}:{self.db_port}/{self.db_name}?charset=utf8mb4'
        )


settings = Settings()