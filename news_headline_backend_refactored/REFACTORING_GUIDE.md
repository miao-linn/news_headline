# 后端重构过程与改造说明

本文档记录了如何将原版后端（`news_headline_backend/`）逐步重构为工程化版本（`news_headline_backend_refactored/`），方便你对照两份代码，理解每一处改动背后的原因与 FastAPI 最佳实践。

> **改造原则**：保持与现有前端（`news_headline_fontend/`）**100% 接口兼容**——所有 URL 路径、HTTP 方法、请求参数、返回字段全部对齐前端，不改前端一行代码。

---

## 一、目录结构对比（重构前 vs 重构后）

```text
原版 news_headline_backend/src/            重构版 news_headline_backend_refactored/src/
├── main.py                                ├── main.py              # 工厂函数 + lifespan 生命周期
├── config/                                ├── core/                # 原 config/ + utils/ 合并收口
│   ├── settings.py                        │   ├── config.py        # 配置（新增 DEBUG/CORS/TOKEN 过期天数）
│   ├── db_conf.py                         │   ├── database.py      # 异步引擎 + 会话生成器
│   └── cache_config.py                    │   ├── redis.py         # Redis 客户端与 JSON 缓存
├── utils/                                 │   ├── security.py      # bcrypt 密码加密与校验
│   ├── auth.py                            │   ├── exceptions.py    # AppException + 全局异常处理器
│   ├── security.py                        │   └── dependencies.py  # DbSession / CurrentUser 依赖别名
│   ├── response.py       <-- 已移除       ├── models/
│   ├── exception.py                       │   ├── base.py          # 全局唯一 Base + TimestampMixin
│   └── exception_handlers.py              │   ├── news.py
├── models/               <-- 4个独立Base  │   ├── user.py
├── schemas/              <-- 缺 news.py   │   ├── favorite.py
├── cache/                                 │   └── history.py
│   └── news_cache.py                      ├── schemas/
├── crud/                                  │   ├── common.py        # CamelModel / ApiResponse[T] / PageData[T]
│   ├── news.py                            │   ├── news.py          # 补齐新闻完整响应模型
│   ├── news_cache.py     <-- 重复代码移除 │   ├── user.py
│   ├── users.py                           │   ├── favorite.py
│   ├── favorite.py                        │   └── history.py
│   └── history.py                         ├── cache/
└── routers/                               │   └── news_cache.py    # 新闻专用 Redis Key 与 TTL
    ├── news.py                            ├── crud/                # 纯数据库操作（无业务、无缓存、无异常）
    ├── users.py                           ├── services/            # 【新增】业务逻辑 + 缓存编排层
    ├── favorite.py                        │   ├── news.py
    └── history.py                         │   ├── user.py
                                           │   ├── favorite.py
                                           │   └── history.py
                                           └── routers/             # 极薄的 HTTP 控制器，全部带响应模型
```

---

## 二、逐步改写过程（6 个核心改造点）

### 第 1 步：用泛型 `ApiResponse[T]` 替代手拼 dict 和 `success_response`

#### 原代码的问题
1. `routers/news.py` 直接手写字典返回 `{'code': 200, 'message': ..., 'data': ...}`，且当缓存未命中时把 SQLAlchemy ORM 对象直接塞进 dict；缓存命中时又返回 Redis 里的 dict，类型不统一。
2. `routers/users.py`、`favorite.py`、`history.py` 用了 `utils/response.py` 里的 `success_response(...)`，返回 `JSONResponse(content=jsonable_encoder(...))`。
   - **最大弊端**：直接返回 `JSONResponse` 会**彻底绕过 FastAPI 的 `response_model` 机制**——不做字段校验、不做敏感字段过滤、不自动转换 alias，打开 `/docs`（Swagger UI）会发现所有接口的响应示例都是空的 `{}`。
3. 多个 Schema 里重复写了大量 `Field(alias='...')` 和 `model_config = ConfigDict(populate_by_name=True, from_attributes=True)`。

#### 重构做法
在 `schemas/common.py` 定义三个通用基类：

```python
class CamelModel(BaseModel):
    """自动完成 Python snake_case ↔ JSON camelCase 转换"""
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )

class ApiResponse(BaseModel, Generic[T]):
    code: int = 200
    message: str = 'success'
    data: T | None = None

class PageData(CamelModel, Generic[T]):
    list: list[T]
    total: int
    has_more: bool
```

路由函数直接在装饰器上声明 `response_model=ApiResponse[...]`：

```python
# 重构前（routers/favorite.py）
@router.get('/list')
async def get_favorite_list(...):
    ...
    return success_response(message="获取收藏列表成功", data=data)

# 重构后（routers/favorite.py）
@router.get('/list', response_model=ApiResponse[PageData[FavoriteNewsItemResponse]], summary='获取收藏列表')
async def get_favorite_list(
    current_user: CurrentUser,
    db: DbSession,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100, alias='pageSize'),
):
    data = await favorite_service.get_favorite_list(db, current_user.id, page=page, page_size=page_size)
    return ApiResponse(message='获取收藏列表成功', data=data)
```

**收益**：
- 删掉了 `utils/response.py`，所有接口返回风格完全一致。
- FastAPI 自动完成字段校验与 `snake_case → camelCase` 序列化。
- `/docs` 自动生成每个接口完整的 JSON 响应文档。

---

### 第 2 步：引入 `services/` 业务逻辑层，让 Router 变薄、CRUD 变纯粹

#### 原代码的问题
1. **CRUD 层职责混乱**：
   - `crud/users.py` 里既有 SQL 查询，又在做密码加密（`security.get_hash_password`）、生成 UUID Token，甚至在 `update_user_info` 里直接 `raise HTTPException(status_code=404)`（数据库层不应该知道 HTTP 状态码）。
   - `crud/news.py` 和 `crud/news_cache.py` 几乎复制粘贴了一整套代码，`routers/news.py` 甚至同时 import 了这两个文件混着调。
   - `crud/news.py` 的 `get_related_news` 直接在 CRUD 里拼前端 JSON 字典。
2. **Router 层塞了业务逻辑**：
   - `routers/users.py` 在路由里做「检查用户名是否已存在 → 建用户 → 建 Token」编排。
   - `routers/favorite.py`、`history.py` 在路由里算 `has_more`、拼装分页对象，还用了 `**news.__dict__`（会把 SQLAlchemy 内部的 `_sa_instance_state` 也解包出来，属于危险写法）。

#### 重构做法
明确三层边界：
- **`routers/`（接口层）**：只解析请求参数、调用 `services`、包装 `ApiResponse` 返回。
- **`services/`（业务层）**：
  - 编排多步业务（如注册：查重 → 哈希密码 → 创建用户 → 签发 Token）。
  - 编排 Cache-Aside 缓存策略（如 `services/news.py` 统一协调 `crud/news.py` 和 `cache/news_cache.py`，彻底删除重复的 `crud/news_cache.py`）。
  - 组装分页结果 `PageData` 和联表 DTO（显式传字段，去掉 `**news.__dict__`）。
  - 业务出错时抛出自定义的 `AppException`，不再依赖 FastAPI 的 `HTTPException`。
- **`crud/`（数据访问层）**：只做纯 SQLAlchemy 增删改查，不碰 Redis、不碰密码加密、不抛 HTTP 异常。

---

### 第 3 步：统一 ORM 基类（`models/base.py`）

#### 原代码的问题
原版在 `models/news.py`、`models/users.py`、`models/favorite.py`、`models/history.py` 里**各自写了一个 `class Base(DeclarativeBase)`**。
- 这会导致 4 套独立的 `metadata`，后续如果要用 `Base.metadata.create_all` 或 Alembic 做数据库迁移，根本扫不全表，跨表外键解析也容易出错。
- `models/favorite.py` 里用的是 `datetime.utcnow`（Python 3.12 已废弃，且和其它表的 `datetime.now` 时区不一致）。

#### 重构做法
- 新建 `models/base.py`，定义全局唯一的 `Base` 和 `TimestampMixin`（`created_at` / `updated_at`）。
- 4 个模型文件全部继承同一个 `Base`，并在 `models/__init__.py` 统一导出。
- 将 `Favorite.created_at` 统一改为 `datetime.now`。

---

### 第 4 步：收口基础设施到 `core/`，升级依赖注入与生命周期

#### 原代码的问题
1. 基础设施分散在 `config/` 和 `utils/` 两个文件夹，职责有重叠。
2. 每个路由函数参数里都重复写一长串：
   `db_session: AsyncSession = Depends(get_db_session)`、`user: User = Depends(get_current_user)`。
3. `utils/auth.py` 用 `Header(..., alias='Authorization')` 拿 token，Swagger UI 识别不到这是认证头，因此 `/docs` 页面无法直接测试需要登录的接口（原代码注释里也提到了「交互式文档得不到 http 请求头里的 token」）。
4. `main.py` 缺少生命周期管理，服务退出时数据库连接池和 Redis 连接没有优雅关闭；CORS 白名单硬编码在 `main.py`。

#### 重构做法
1. **依赖别名（`core/dependencies.py`）**：使用 FastAPI 官方推荐的 `Annotated` 写法：
   ```python
   auth_header_scheme = APIKeyHeader(name='Authorization', auto_error=False)
   DbSession = Annotated[AsyncSession, Depends(get_db_session)]
   CurrentUser = Annotated[User, Depends(get_current_user)]
   ```
   - 路由签名变得非常清爽：`async def get_user_info(current_user: CurrentUser)`。
   - 使用 `APIKeyHeader` 后，Swagger UI 右上角会出现 **Authorize** 按钮，填入 token 就能直接调试所有登录态接口，同时依然兼容前端直接传 token 或 `Bearer <token>`。
2. **`lifespan` 生命周期（`main.py`）**：应用退出时自动执行 `await redis_client.aclose()` 和 `await async_engine.dispose()`。
3. **配置集中化（`core/config.py`）**：把 `debug`、`cors_origins`、`token_expire_days`、`db_echo` 全部收进 `Settings`，通过 `.env` 控制，不再硬编码。

---

### 第 5 步：完善全局异常处理（`core/exceptions.py`）

#### 原代码的问题
1. `DEBUG_MODE = True` 硬编码在 `utils/exception.py` 里，没有走环境变量配置。
2. 缺少 `RequestValidationError` 处理器：当请求参数缺失或格式不对时，FastAPI 默认返回 `{"detail": [...]}`，和项目统一的 `{code, message, data}` 结构不一致。
3. `IntegrityError` 处理器只要看到 `"Duplicate entry"` 就一律返回 `"用户名已存在"`，实际上重复收藏或手机号重复也会触发 `Duplicate entry`。
4. 业务异常用 `print()` 打印或直接静默，没有用标准 `logging`。

#### 重构做法
- 新增自定义 `AppException(status_code, message)`，Service 层只抛业务异常。
- 补充 `RequestValidationError` 处理器，让 422 校验失败也返回 `{code: 422, message: ..., data: ...}`。
- 细化 `IntegrityError` 分支：分别识别 `username_UNIQUE`、`phone_UNIQUE`、`user_news_unique`、`FOREIGN KEY`。
- 用 `settings.debug` 控制是否在错误响应的 `data` 中暴露堆栈详情，并用 `logging` 记录异常日志。

---

### 第 6 步：顺手修复的 6 个隐藏 Bug

在逐行读原代码时，还发现了几个平时不太容易注意到、但确实存在的 Bug，重构版一并修掉了：

| # | 位置（原版） | 原来的问题 | 重构版修复 |
| --- | --- | --- | --- |
| 1 | `crud/news_cache.py:58` | 缓存新闻列表时用了 `by_alias=False`，导致接口返回 `publish_time` / `category_id`（下划线），而前端 `NewsItem.vue` 读的是 `publishTime`（驼峰），列表页发布时间显示不出来 | 路由声明 `ApiResponse[PageData[NewsItemBase]]`，FastAPI 自动按 `CamelModel` 输出 `publishTime` / `categoryId` |
| 2 | `routers/users.py:87-89` | `PUT /api/user/update` 调完 `update_user_info` 后丢弃了返回值，返回的是**更新前**的旧 `user` 对象 | `services/user.py` 返回更新后的 `UserInfoResponse` |
| 3 | `routers/users.py:96-98` | 修改密码时如果原密码输错，返回 `500 Internal Server Error` | 改为 `400 Bad Request`（`原密码错误`） |
| 4 | `routers/news.py:85` | 新闻详情先查库、再自增 `views`，返回的还是自增前的旧浏览量（少 1） | `services/news.py` 自增后同步更新返回的 `views` 并回写缓存 |
| 5 | `config/cache_config.py:49` | 注释写着「保留中文不转义」，但代码写的是 `ensure_ascii=True`（刚好相反） | 改为 `ensure_ascii=False` |
| 6 | `crud/news.py:11,23` | `get_categories` 没按 `sort_order` 排序；`get_news_list` 没按 `publish_time` 倒序 | 分别补上 `order_by(Category.sort_order.asc())` 和 `order_by(News.publish_time.desc())` |

---

## 三、如何运行重构版进行对照体验

重构版已经复制好了 `.env` 和 `pyproject.toml`，在 `news_headline_backend_refactored/` 目录下直接运行即可（建议换个端口或先停掉原版后端）：

```bash
cd news_headline_backend_refactored
uv sync
uv run uvicorn main:app --reload --app-dir src --port 8000
```

启动后可以打开 <http://127.0.0.1:8000/docs> 对比两版的 Swagger 文档变化：
1. 每个接口都有完整的 Response Schema（不再是空 `{}`）。
2. 右上角多了 **Authorize** 按钮，登录后拿到 token 填进去就可以直接在页面测收藏、历史、用户信息接口。
3. 可以直接切回前端页面操作，验证所有功能与原版完全兼容。
