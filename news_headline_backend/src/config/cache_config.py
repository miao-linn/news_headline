import json
from typing import Any

import redis.asyncio as redis


REDIS_HOST = 'localhost'
REDIS_PORT = 6379
REDIS_DB = 0


# 创建 Redis 对象
redis_client = redis.Redis(
    host=REDIS_HOST,    # Redis 主机名
    port=REDIS_PORT,    # Redis 端口号
    db=REDIS_DB,        # Redis 数据库编号
    decode_responses=True   # 是否将字节数据解码为字符串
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


