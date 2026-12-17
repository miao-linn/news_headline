# 新闻头条 News Headline

一个基于 **FastAPI + SQLAlchemy 2.0（异步）+ MySQL + Redis + Vue 3** 的前后端分离新闻资讯应用。

> 仓库中同时保留了**初版后端**（`news_headline_backend/`）与**工程化分层重构版**（`news_headline_backend_refactored/`），并附有完整的[后端重构过程与改造说明](news_headline_backend_refactored/REFACTORING_GUIDE.md)。

---

## 功能特性

- **全链路异步架构**：后端基于 FastAPI + SQLAlchemy 2.0 Async + `aiomysql` + `redis.asyncio`，避免阻塞事件循环。
- **清晰的分层设计与数据契约**（重构版）：采用 `Router → Service → CRUD / Cache` 分层；通过泛型 `ApiResponse[T]`、`PageData[T]` 与 `CamelModel` 配合 `response_model`，实现字段自动校验、敏感字段过滤、`snake_case ↔ camelCase` 转换及完整的 OpenAPI 文档生成。
- **热点缓存与降级容错**：对分类、新闻列表、详情与相关推荐实现 Redis Cache-Aside 缓存并区分 TTL 防雪崩；Redis 异常时 2 秒超时快速降级查库，保障核心接口可用性。
- **并发安全与数据一致性**：新闻浏览量采用数据库层面原子自增（`views = views + 1`）；收藏表通过 `(user_id, news_id)` 联合唯一约束防重复；密码使用 bcrypt 哈希存储。
- **完整的前后端功能闭环**：支持新闻分类/分页/详情与相关推荐、Token 认证、个人资料与密码修改、收藏/浏览历史联表分页、AI 多轮对话、暗黑模式与中英文切换。

---

## 技术栈

- **后端**：Python 3.12 · FastAPI · SQLAlchemy 2.0 (Async) · Pydantic v2 · Passlib (bcrypt) · Uvicorn · uv
- **数据存储**：MySQL 8 (`aiomysql`) · Redis (`redis.asyncio`)
- **前端**：Vue 3.5 · Vite 7 · Pinia 3 · Vue Router 4 · Vant 4 · Axios · Vue I18n · marked + DOMPurify

---

## 架构与目录结构

```mermaid
flowchart LR
    FE["Vue 3 前端<br/>(Vite + Pinia + Vant)"] -->|HTTP / JSON| R["Routers 层<br/>参数校验 / response_model"]
    R --> S["Services 层<br/>业务编排 / 缓存策略"]
    S -->|Cache-Aside| C["Redis 缓存<br/>分类 / 列表 / 详情 / 推荐"]
    S --> D["CRUD 层<br/>SQLAlchemy 2.0 Async"]
    D --> DB[("MySQL 8")]
```

```text
news_headline/
├── news_headline_backend_refactored/   # 后端重构版（Router → Service → CRUD / Cache）
│   ├── src/
│   │   ├── main.py                     # 应用入口、CORS、lifespan 生命周期
│   │   ├── core/                       # 配置、异步数据库、Redis、鉴权依赖、全局异常
│   │   ├── models/                     # 统一 Base 的 SQLAlchemy ORM 模型
│   │   ├── schemas/                    # 泛型 ApiResponse[T] / PageData[T] / CamelModel
│   │   ├── services/                   # 业务逻辑与缓存编排层
│   │   ├── crud/                       # 纯数据库访问层
│   │   ├── cache/                      # 新闻缓存 Key 与 TTL 封装
│   │   └── routers/                    # 薄路由控制器（全量声明 response_model）
│   └── REFACTORING_GUIDE.md            # 初版 → 重构版 逐项改造详解
├── news_headline_backend/              # 后端初版（课程原始实现，保留作对比）
├── news_headline_fontend/              # Vue 3 + Vite 移动端前端
├── database.sql                        # 建库建表 + 初始化测试数据
└── dev.py                              # 跨平台一键启动脚本（Ctrl+C 同时停止前后端）
```

---

## 核心接口总览

> 完整请求/响应模型与在线调试请启动后端后访问 Swagger UI：<http://127.0.0.1:8000/docs>（或 ReDoc：<http://127.0.0.1:8000/redoc>）

| 模块 | 方法 | 路径 | 说明 | 鉴权 |
| --- | --- | --- | --- | :---: |
| **新闻** | `GET` | `/api/news/categories` | 获取新闻分类列表（Redis 缓存） | 否 |
| | `GET` | `/api/news/list` | 分页获取分类新闻列表（Redis 缓存） | 否 |
| | `GET` | `/api/news/detail` | 获取新闻详情、原子递增浏览量并返回相关推荐 | 否 |
| **用户** | `POST` | `/api/user/register` | 用户注册（bcrypt 加密 + 签发 7 天 Token） | 否 |
| | `POST` | `/api/user/login` | 用户登录 | 否 |
| | `GET` | `/api/user/info` | 获取当前用户信息 | 是 |
| | `PUT` | `/api/user/update` | 更新个人资料（昵称、简介、性别等） | 是 |
| | `PUT` | `/api/user/password` | 修改登录密码 | 是 |
| **收藏** | `GET` | `/api/favorite/check` | 检查新闻是否已收藏 | 是 |
| | `POST` | `/api/favorite/add` | 添加收藏 | 是 |
| | `DELETE` | `/api/favorite/remove` | 取消收藏 | 是 |
| | `GET` | `/api/favorite/list` | 收藏列表（联表查询 + 分页） | 是 |
| | `DELETE` | `/api/favorite/clear` | 清空收藏 | 是 |
| **历史** | `POST` | `/api/history/add` | 添加 / 刷新浏览记录 | 是 |
| | `GET` | `/api/history/list` | 浏览历史列表（按浏览时间倒序分页） | 是 |
| | `DELETE` | `/api/history/delete/{news_id}` | 删除单条浏览记录 | 是 |
| | `DELETE` | `/api/history/clear` | 清空浏览历史 | 是 |

---

## 数据库与缓存设计

### 数据库表（共 6 张，见 `database.sql`）

| 表名 | 说明 | 关键约束 / 索引 |
| --- | --- | --- |
| `user` | 用户表 | `username`、`phone` 唯一索引；`password` 存 bcrypt 哈希 |
| `user_token` | 令牌表 | `token` 唯一索引；每用户一条，7 天过期 |
| `news_category` | 新闻分类表 | `name` 唯一，`sort_order` 控制展示顺序 |
| `news` | 新闻表 | 外键 `category_id`；`idx_publish_time` 索引 |
| `favorite` | 收藏表 | `(user_id, news_id)` 联合唯一约束，`ON DELETE CASCADE` |
| `history` | 浏览历史表 | 外键 `user_id` / `news_id`；`idx_view_time` 索引 |

### Redis 缓存策略（Cache-Aside）

| 业务数据 | Key 格式 | 默认 TTL |
| --- | --- | --- |
| 新闻分类 | `news:categories` | 7200s（2 小时） |
| 新闻列表 | `news:list:{categoryId}:{page}:{pageSize}` | 600s（10 分钟） |
| 新闻详情 | `news:detail:{newsId}` | 1800s（30 分钟） |
| 相关推荐 | `news:related:{newsId}:{categoryId}` | 1800s（30 分钟） |

---

## 快速开始

> **环境要求**：Python >= 3.12 · `uv` · Node.js >= 20 · MySQL 8 · Redis 6+

### 1. 初始化数据库

```bash
mysql -u root -p --default-character-set=utf8mb4 < database.sql
```

### 2. 配置环境变量

复制模板并填入本地 `DB_PASSWORD`（以及可选的 `VITE_AI_API_KEY`）：

```bash
# 后端（如启动重构版，同步复制到 news_headline_backend_refactored/.env）
copy news_headline_backend\.env.example news_headline_backend\.env

# 前端
copy news_headline_fontend\.env.example news_headline_fontend\.env.local
```

### 3. 安装依赖

```bash
cd news_headline_backend && uv sync
cd ../news_headline_fontend && npm install
```

### 4. 一键启动前后端

在仓库根目录执行：

```bash
uv run dev.py                 # 启动初版后端 (8000) + 前端 (5173)
uv run dev.py --refactored    # 启动重构版后端 (8000) + 前端 (5173)
uv run dev.py --port 8001     # 指定后端端口
```

- 前端页面：<http://localhost:5173>
- 后端接口文档：<http://127.0.0.1:8000/docs>
- 按 **`Ctrl+C`** 自动彻底停止前后端服务。

---

## 附录

<details>
<summary>使用 Docker 快速启动 MySQL 与 Redis</summary>

```bash
# MySQL 8
docker run -d --name mysql --restart unless-stopped -p 3306:3306 \
  -e MYSQL_ROOT_PASSWORD=your_password \
  -v mysql-data:/var/lib/mysql \
  mysql:8.0 --character-set-server=utf8mb4 --collation-server=utf8mb4_unicode_ci

# Redis 7
docker run -d --name redis --restart unless-stopped -p 6379:6379 \
  -v redis-data:/data \
  redis:7.2-alpine redis-server --appendonly yes
```

</details>

<details>
<summary>环境变量清单与常见问题</summary>

**后端 `.env` 主要变量**：`DEBUG`、`DB_HOST`、`DB_PORT`、`DB_USER`、`DB_PASSWORD`、`DB_NAME`、`REDIS_HOST`、`REDIS_PORT`、`REDIS_DB`（密码含 `@`、`:`、`/` 等特殊字符无需手动转义）。

**前端 `.env.local` 主要变量**：`VITE_API_BASE_URL`（默认 `http://127.0.0.1:8000`）、`VITE_AI_API_ENDPOINT`、`VITE_AI_API_KEY`、`VITE_AI_MODEL`。

**常见问题**：
- **手动单独启动后端报 `No module named 'routers'`** → 需要在后端目录加 `--app-dir src`：`uv run uvicorn main:app --reload --app-dir src`。
- **未启动 Redis 会报错吗？** → 不会。Redis 客户端已设置 2 秒超时且不重试，不可用时自动降级查询 MySQL。
- **前端跨域报错** → 检查 `core/config.py`（或初版 `main.py`）的 `cors_origins` 是否包含当前 Vite 端口。

</details>
