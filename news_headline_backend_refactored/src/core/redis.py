"""Redis 异步客户端与基础缓存读写封装"""

import json
import logging
from typing import Any

import redis.asyncio as redis
from redis.asyncio.retry import Retry
from redis.backoff import NoBackoff

from core.config import settings

logger = logging.getLogger(__name__)

redis_client = redis.Redis(
    host=settings.redis_host,
    port=settings.redis_port,
    db=settings.redis_db,
    decode_responses=True,
    socket_connect_timeout=2,
    socket_timeout=2,
    retry=Retry(NoBackoff(), 0),  # Redis 不可用时立即降级查库，避免阻塞请求
)


async def get_cache(key: str) -> str | None:
    try:
        return await redis_client.get(key)
    except Exception as exc:
        logger.warning('读取缓存失败 key=%s: %s', key, exc)
        return None


async def get_json_cache(key: str) -> Any:
    raw = await get_cache(key)
    if raw is None:
        return None
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        logger.warning('解析 JSON 缓存失败 key=%s: %s', key, exc)
        return None


async def set_cache(key: str, value: Any, expire: int = 3600) -> bool:
    try:
        if isinstance(value, (dict, list)):
            value = json.dumps(value, ensure_ascii=False)
        await redis_client.setex(key, expire, value)
        return True
    except Exception as exc:
        logger.warning('写入缓存失败 key=%s: %s', key, exc)
        return False


async def delete_cache(*keys: str) -> bool:
    if not keys:
        return True
    try:
        await redis_client.delete(*keys)
        return True
    except Exception as exc:
        logger.warning('删除缓存失败 keys=%s: %s', keys, exc)
        return False
