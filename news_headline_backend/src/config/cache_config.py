import json
from typing import Any

import redis.asyncio as redis
from redis.backoff import NoBackoff
from redis.asyncio.retry import Retry

from config.settings import settings


# 创建 Redis 对象
redis_client = redis.Redis(
    host=settings.redis_host,   # Redis 主机名
    port=settings.redis_port,   # Redis 端口号
    db=settings.redis_db,       # Redis 数据库编号
    decode_responses=True,  # 是否将字节数据解码为字符串
    socket_connect_timeout=2,   # 连接超时（秒）
    socket_timeout=2,           # 读写超时（秒）
    retry=Retry(NoBackoff(), 0) # 不重试：Redis 挂了立刻降级查库，避免每个请求卡几十秒
)


# 读取: 字符串
async def get_cache(key: str):
    try:
        return await redis_client.get(key)
    except Exception as e:
        print(f'获取缓存失败 {e}')
        return None


# 读取: 列表或字典
async def get_json_cache(key: str):
    try:
        data = await redis_client.get(key)
        if data:
            return json.loads(data)
        else:
            return None
    except Exception as e:
        print(f'获取 json 缓存失败 {e}')
        return None


# 设置缓存 setex(key, expire, value)
async def set_cache(key: str, value: Any, expire: int = 3600):
    try:
        if isinstance(value, (dict, list)):
            value = json.dumps(value, ensure_ascii=True)    # 保留中文, 不转义
        await redis_client.setex(key, expire, value)
        return True
    except Exception as e:
        print(f'设置缓存失败 {e}')
        return False


