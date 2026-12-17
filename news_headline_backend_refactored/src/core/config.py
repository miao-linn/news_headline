"""集中管理应用配置：优先读取 .env，未配置时使用默认值"""

from pathlib import Path
from urllib.parse import quote

from pydantic_settings import BaseSettings, SettingsConfigDict


# 项目根目录：src/core/config.py → parents[2] 为 news_headline_backend/
BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """应用配置项，字段名对应 .env 中的变量名（大小写不敏感）"""

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / '.env',
        env_file_encoding='utf-8',
        extra='ignore',
    )

    # ---------- 应用 ----------
    app_title: str = '新闻头条 API'
    app_version: str = '0.2.0'
    debug: bool = True
    cors_origins: list[str] = [
        'http://localhost:5173',
        'http://127.0.0.1:5173',
        'http://localhost:5174',
        'http://127.0.0.1:5174',
    ]

    # ---------- 认证 ----------
    token_expire_days: int = 7

    # ---------- 数据库 ----------
    db_host: str = 'localhost'
    db_port: int = 3306
    db_user: str = 'root'
    db_password: str = ''
    db_name: str = 'news_app'
    db_echo: bool = False

    # ---------- Redis ----------
    redis_host: str = 'localhost'
    redis_port: int = 6379
    redis_db: int = 0

    @property
    def database_url(self) -> str:
        """拼接 SQLAlchemy 异步连接串"""
        password = quote(self.db_password, safe='')
        return (
            f'mysql+aiomysql://{self.db_user}:{password}'
            f'@{self.db_host}:{self.db_port}/{self.db_name}?charset=utf8mb4'
        )


settings = Settings()
