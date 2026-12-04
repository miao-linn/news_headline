# News Headline Backend

FastAPI + SQLAlchemy（异步）+ MySQL + Redis 实现的新闻资讯后端。

完整的项目说明、接口文档和前端启动方式见仓库根目录的 [README](../README.md)。

## 启动

```bash
uv sync
uv run uvicorn main:app --reload --app-dir src
```

- Swagger UI：<http://127.0.0.1:8000/docs>
- ReDoc：<http://127.0.0.1:8000/redoc>

## 配置

- 数据库连接：`src/config/db_conf.py`
- Redis 连接：`src/config/cache_config.py`
