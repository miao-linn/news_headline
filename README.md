# 新闻头条 News Headline

一个仿今日头条的**前后端分离**新闻资讯应用。后端提供 RESTful API，前端是移动端优先的 Vue 单页应用。

- 后端：FastAPI + SQLAlchemy（异步）+ MySQL + Redis
- 前端：Vue 3 + Vite + Pinia + Vue Router + Vant

## 目录

- [功能特性](#功能特性)
- [技术栈](#技术栈)
- [项目结构](#项目结构)
- [快速开始](#快速开始)
- [配置说明](#配置说明)
- [API 文档](#api-文档)
- [数据库设计](#数据库设计)
- [缓存设计](#缓存设计)
- [异常处理](#异常处理)
- [常见问题](#常见问题)

## 功能特性

### 前端

- **新闻浏览**：首页推荐、分类切换、详情阅读（Markdown 渲染 + DOMPurify 防 XSS）
- **用户系统**：注册、登录、个人资料修改、修改密码
- **收藏**：收藏 / 取消收藏、收藏列表分页
- **浏览历史**：进入详情页自动记录、列表分页、单条删除、一键清空
- **AI 对话**：调用兼容 OpenAI 格式的大模型接口，支持多轮对话
- **个性化**：中英文切换（zh-CN / en-US）、明暗主题切换，用户状态本地持久化

### 后端

- 用户注册 / 登录，基于 Token 的认证（有效期 7 天）
- 密码使用 bcrypt 哈希存储，不落明文
- 新闻分类、列表（分页 + 分类筛选）、详情、相关推荐
- 浏览量原子自增（数据库层面 `views = views + 1`，并发安全）
- 收藏与浏览历史的增删查、清空
- Redis 热点数据缓存，降低数据库压力
- 统一响应结构 + 四层全局异常处理

## 技术栈

| 分类 | 技术 |
| --- | --- |
| 前端框架 | Vue 3.5 |
| 构建工具 | Vite 7 |
| 状态管理 | Pinia 3 + pinia-plugin-persistedstate |
| 路由 | Vue Router 4 |
| UI 组件库 | Vant 4 |
| 国际化 | Vue I18n 9（zh-CN / en-US） |
| 网络请求 | Axios |
| Markdown 渲染 | marked + DOMPurify |
| 后端框架 | FastAPI |
| ORM | SQLAlchemy 2.0（异步） |
| 数据校验 | Pydantic v2 |
| 数据库 | MySQL 8 + aiomysql |
| 缓存 | Redis + redis.asyncio |
| 密码加密 | Passlib + bcrypt |
| ASGI 服务器 | Uvicorn |
| Python 版本 | 3.12 |

## 项目结构

```text
news_headline/
├── news_headline_backend/              # FastAPI 后端
│   ├── src/
│   │   ├── main.py                     # 应用入口：创建 app、注册 CORS / 路由 / 异常处理
│   │   ├── config/                     # 数据库、Redis 连接配置
│   │   ├── models/                     # SQLAlchemy ORM 模型
│   │   ├── schemas/                    # Pydantic 请求 / 响应模型
│   │   ├── crud/                       # 数据访问层
│   │   ├── routers/                    # 路由层，按模块拆分
│   │   ├── cache/                      # 新闻缓存读写
│   │   └── utils/                      # 鉴权、密码加密、统一响应、异常处理
│   ├── pyproject.toml                  # 依赖声明
│   └── uv.lock                         # 依赖锁定文件
│
├── news_headline_fontend/              # Vue 3 + Vite 前端
│   ├── src/
│   │   ├── main.js                     # 应用入口
│   │   ├── App.vue
│   │   ├── config/api.js               # 后端地址、AI 接口配置
│   │   ├── router/index.js             # 路由表
│   │   ├── store/                      # Pinia：user / theme / language / news / favorite / history
│   │   ├── i18n/                       # 中英文语言包
│   │   ├── components/                 # NewsItem、TabBar 等公共组件
│   │   ├── views/                      # Home / Category / NewsDetail / Favorite / History /
│   │   │                               # My / Profile / Settings / Login / Register / AIChat
│   │   └── assets/
│   ├── index.html
│   ├── vite.config.js
│   └── package.json
│
├── database.sql                        # 建库建表 + 初始数据（分类、新闻、测试账号）
├── .gitignore
└── README.md
```

## 快速开始

### 环境要求

| 依赖 | 版本 | 说明 |
| --- | --- | --- |
| Python | >= 3.12 | 后端 |
| uv | 最新版 | Python 包管理器，按 `uv.lock` 还原依赖 |
| Node.js | >= 20.19 | Vite 7 的要求 |
| MySQL | 8.x | 数据库 |
| Redis | 6.x 及以上 | 缓存；Windows 可用 [Memurai](https://www.memurai.com/) 或 [tporadowski/redis](https://github.com/tporadowski/redis/releases) |

### 1. 初始化数据库

在项目根目录执行（脚本里已包含 `CREATE DATABASE IF NOT EXISTS news_app` 和 `USE news_app`）：

```bash
mysql -u root -p < database.sql
```

脚本会创建 6 张表，并写入新闻分类、示例新闻和一个测试账号。

### 2. 启动 Redis

确保本机 Redis 已启动，默认地址 `localhost:6379`。可用以下命令验证：

```bash
redis-cli ping
# 返回 PONG 即正常
```

### 3. 启动后端

```bash
cd news_headline_backend

# 按 uv.lock 安装依赖（会创建 .venv）
uv sync

# 启动开发服务器
uv run uvicorn main:app --reload --app-dir src
```

> **`--app-dir src` 不能省略**：`main.py` 里使用的是 `from routers import ...`、`from utils...` 这类顶层导入，必须把 `src/` 加入模块搜索路径。等价做法是 `cd src` 后再执行 `uv run uvicorn main:app --reload`。

启动成功后：

- 服务地址：<http://127.0.0.1:8000>
- Swagger UI：<http://127.0.0.1:8000/docs>（可直接在页面上调试接口）
- ReDoc：<http://127.0.0.1:8000/redoc>

### 4. 启动前端

```bash
cd news_headline_fontend
npm install
npm run dev
```

打开终端提示的地址（默认 <http://localhost:5173>）。前端默认请求 `http://127.0.0.1:8000`，如果后端地址不同，修改 `src/config/api.js`。

生产构建：

```bash
npm run build     # 产物输出到 dist/
npm run preview   # 本地预览构建结果
```

## 配置说明

### 数据库

`news_headline_backend/src/config/db_conf.py`：

```python
your_username = 'your_username'
your_password = 'your_password'

async_engine = create_async_engine(
    f'mysql+aiomysql://{your_username}:{your_password}@localhost:3306/news_app?charset=utf8mb4',
    echo=False,
    pool_size=10,
    max_overflow=20,
)
```

- `localhost`：数据库在本机时不需要改。
- 需要改的场景：数据库跑在 Docker 容器（用容器名或宿主机 IP）、远程服务器（填服务器地址）、或本机 `localhost` 被解析成 IPv6 `::1` 而 MySQL 只监听 IPv4（改成 `127.0.0.1`）。
- ⚠️ 不要把自己的真实密码提交到仓库：提交前确认 `git status` 里没有 `db_conf.py` 的改动，仓库版本请保持 `your_username` / `your_password` 占位符。

### Redis

`news_headline_backend/src/config/cache_config.py`：

```python
REDIS_HOST = 'localhost'
REDIS_PORT = 6379
REDIS_DB = 0
```

### 前端

`news_headline_fontend/src/config/api.js`：

```javascript
export const apiConfig = {
  baseURL: 'http://127.0.0.1:8000',   // 后端地址
}

export const aiChatConfig = {
  apiEndpoint: 'https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions',
  apiKey: 'your api key',             // 填入自己的 Key，不要提交真实 Key
}
```

## API 文档

### 基础信息

| 项 | 值 |
| --- | --- |
| Base URL | `http://127.0.0.1:8000` |
| 认证方式 | 请求头 `Authorization: Bearer <token>`（服务端会去掉 `Bearer ` 前缀，直接传 token 也可） |
| Token 有效期 | 7 天 |
| 数据格式 | JSON（请求与响应） |

统一响应结构：

```json
{
  "code": 200,
  "message": "success",
  "data": {}
}
```

分页数据的 `data` 结构：

```json
{
  "list": [],
  "total": 100,
  "hasMore": true
}
```

### 接口总览

**新闻模块** `/api/news`

| 方法 | 路径 | 说明 | 需要登录 |
| --- | --- | --- | :---: |
| GET | `/api/news/categories` | 获取新闻分类列表 | 否 |
| GET | `/api/news/list` | 获取新闻列表（分页、按分类筛选） | 否 |
| GET | `/api/news/detail` | 获取新闻详情（浏览量 +1，含相关推荐） | 否 |

**用户模块** `/api/user`

| 方法 | 路径 | 说明 | 需要登录 |
| --- | --- | --- | :---: |
| POST | `/api/user/register` | 用户注册 | 否 |
| POST | `/api/user/login` | 用户登录 | 否 |
| GET | `/api/user/info` | 获取当前用户信息 | 是 |
| PUT | `/api/user/update` | 更新用户信息 | 是 |
| PUT | `/api/user/password` | 修改密码 | 是 |

**收藏模块** `/api/favorite`

| 方法 | 路径 | 说明 | 需要登录 |
| --- | --- | --- | :---: |
| GET | `/api/favorite/check` | 检查新闻是否已收藏 | 是 |
| POST | `/api/favorite/add` | 添加收藏 | 是 |
| DELETE | `/api/favorite/remove` | 取消收藏 | 是 |
| GET | `/api/favorite/list` | 获取收藏列表（分页） | 是 |
| DELETE | `/api/favorite/clear` | 清空收藏 | 是 |

**浏览历史模块** `/api/history`

| 方法 | 路径 | 说明 | 需要登录 |
| --- | --- | --- | :---: |
| POST | `/api/history/add` | 添加 / 更新浏览记录 | 是 |
| GET | `/api/history/list` | 获取浏览历史（分页） | 是 |
| DELETE | `/api/history/delete/{news_id}` | 删除单条浏览记录 | 是 |
| DELETE | `/api/history/clear` | 清空浏览历史 | 是 |

### 用户模块

#### 用户注册 `POST /api/user/register`

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| username | string | 是 | 用户名，唯一 |
| password | string | 是 | 密码，bcrypt 哈希后存储 |

```json
// 请求
{ "username": "example_user", "password": "123456" }

// 响应
{
  "code": 200,
  "message": "注册成功",
  "data": {
    "token": "0f8c3b2e-...",
    "userInfo": {
      "id": 1,
      "username": "example_user",
      "nickname": null,
      "avatar": "https://fastly.jsdelivr.net/npm/@vant/assets/cat.jpeg",
      "gender": "unknown",
      "bio": "这个人很懒，什么都没留下"
    }
  }
}
```

用户名已存在时返回 `400`，`message` 为 `用户已存在`。

#### 用户登录 `POST /api/user/login`

参数同上；用户名或密码错误返回 `401`，`message` 为 `用户名或密码错误`。

```json
{ "username": "example_user", "password": "123456" }
```

响应结构与注册相同（`token` + `userInfo`）。

#### 获取用户信息 `GET /api/user/info`

需要认证，无参数。`data` 为 `userInfo` 对象。

#### 更新用户信息 `PUT /api/user/update`

需要认证，字段均可选：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| nickname | string | 否 | 昵称，最长 50 |
| avatar | string | 否 | 头像 URL，最长 255 |
| gender | string | 否 | `male` / `female` / `unknown` |
| bio | string | 否 | 个人简介，最长 500 |
| phone | string | 否 | 手机号 |

```json
{ "bio": "这是我的个人简介" }
```

#### 修改密码 `PUT /api/user/password`

需要认证：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| oldPassword | string | 是 | 当前密码 |
| newPassword | string | 是 | 新密码，至少 6 位 |

```json
{ "oldPassword": "123456", "newPassword": "abcdef" }
```

成功返回 `{"code": 200, "message": "修改密码成功", "data": null}`。

### 新闻模块

#### 获取分类 `GET /api/news/categories`

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| skip | integer | 否 | 跳过条数，默认 0 |
| limit | integer | 否 | 返回条数，默认 100 |

```json
{
  "code": 200,
  "message": "获取新闻分类成功",
  "data": [
    { "id": 1, "name": "科技", "sort_order": 0 }
  ]
}
```

#### 获取新闻列表 `GET /api/news/list`

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| categoryId | integer | 是 | 分类 ID |
| page | integer | 否 | 页码，默认 1 |
| pageSize | integer | 否 | 每页条数，默认 10，最大 100 |

```
GET /api/news/list?categoryId=1&page=1&pageSize=10
```

```json
{
  "code": 200,
  "message": "获取新闻列表成功",
  "data": {
    "list": [
      {
        "id": 1,
        "title": "新闻标题",
        "description": "新闻简介",
        "image": null,
        "author": null,
        "category_id": 1,
        "views": 0,
        "publish_time": "2025-01-01T10:00:00"
      }
    ],
    "total": 100,
    "hasMore": true
  }
}
```

#### 获取新闻详情 `GET /api/news/detail`

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| id | integer | 是 | 新闻 ID |

详情接口会把该新闻的 `views` 加 1，并返回最多 5 条同分类的相关新闻。新闻不存在时返回 `404`。

```json
{
  "code": 200,
  "message": "获取新闻详情成功",
  "data": {
    "id": 1,
    "title": "新闻标题",
    "image": null,
    "content": "新闻正文",
    "author": null,
    "publishTime": "2025-01-01T10:00:00",
    "categoryId": 1,
    "views": 1,
    "relatedNews": []
  }
}
```

### 收藏模块

#### 检查收藏状态 `GET /api/favorite/check`

需要认证，参数 `newsId`（必填）：

```json
{
  "code": 200,
  "message": "获取收藏状态成功",
  "data": { "isFavorite": true }
}
```

#### 添加收藏 `POST /api/favorite/add`

需要认证，请求体：

```json
{ "newsId": 1 }
```

返回新增的收藏记录：

```json
{
  "code": 200,
  "message": "收藏成功",
  "data": { "id": 1, "user_id": 1, "news_id": 1, "created_at": "2025-01-01T10:00:00" }
}
```

同一用户对同一新闻只能收藏一次（数据库联合唯一约束），重复收藏会返回 `400`。

#### 取消收藏 `DELETE /api/favorite/remove`

需要认证，参数 `newsId`（必填）。成功返回 `{"code": 200, "message": "取消收藏成功", "data": null}`。

#### 收藏列表 `GET /api/favorite/list`

需要认证，参数 `page`（默认 1）、`pageSize`（默认 10，最大 100）。

```json
{
  "code": 200,
  "message": "获取收藏列表成功",
  "data": {
    "list": [
      {
        "id": 1,
        "title": "新闻标题",
        "description": "新闻简介",
        "image": null,
        "author": null,
        "categoryId": 1,
        "views": 10,
        "publishTime": "2025-01-01T10:00:00",
        "favoriteId": 1,
        "favoriteTime": "2025-01-02T08:00:00"
      }
    ],
    "total": 1,
    "hasMore": false
  }
}
```

#### 清空收藏 `DELETE /api/favorite/clear`

需要认证。`message` 会带上删除条数，如 `清空了3条收藏记录`。

### 浏览历史模块

#### 添加浏览记录 `POST /api/history/add`

需要认证，请求体 `{ "newsId": 1 }`。同一新闻重复浏览不会新增记录，而是更新 `view_time`。

```json
{
  "code": 200,
  "message": "添加成功",
  "data": { "id": 1, "user_id": 1, "news_id": 1, "view_time": "2025-01-01T10:00:00" }
}
```

#### 浏览历史列表 `GET /api/history/list`

需要认证，参数 `page`（默认 1）、`pageSize`（默认 10，最大 100），按浏览时间倒序。

列表项结构同收藏列表，时间字段为 `viewTime`，记录 ID 为 `historyId`。

#### 删除单条记录 `DELETE /api/history/delete/{news_id}`

需要认证。**注意路径参数是新闻 ID（`news_id`），不是历史记录 ID。** 记录不存在时返回 `404`。

#### 清空浏览历史 `DELETE /api/history/clear`

需要认证，成功返回 `{"code": 200, "message": "清空成功", "data": null}`。

## 数据库设计

建表脚本见根目录 `database.sql`，包含 6 张表：

| 表名 | 说明 | 关键字段 / 约束 |
| --- | --- | --- |
| `user` | 用户信息 | `username`、`phone` 唯一；`password` 存 bcrypt 哈希 |
| `user_token` | 登录令牌 | `token` 唯一；每用户一条，登录时覆盖；7 天过期 |
| `news_category` | 新闻分类 | `name` 唯一，`sort_order` 控制排序 |
| `news` | 新闻内容 | 外键 `category_id`；`idx_publish_time` 索引 |
| `favorite` | 收藏记录 | `(user_id, news_id)` 联合唯一，`ON DELETE CASCADE` |
| `history` | 浏览历史 | 外键 `user_id` / `news_id`；`view_time` 上有索引 |

## 缓存设计

后端使用 Redis 缓存热点数据，均为 JSON 字符串：

| 数据类型 | 缓存 Key | 过期时间 |
| --- | --- | --- |
| 新闻分类 | `news:categories` | 2 小时（7200s） |
| 新闻列表 | `news_list:{分类ID}:{页码}:{每页数量}` | 30 分钟（1800s） |
| 新闻详情 | `news:detail:{新闻ID}` | 30 分钟（1800s） |
| 相关推荐 | `news:related:{新闻ID}:{分类ID}` | 30 分钟（1800s） |

策略说明：

- 读多写少的数据优先走缓存，未命中再查库并回写。
- 采用**缓存失效**而不是主动更新，数据变更后让旧缓存自然过期。
- 不同数据类型设置不同 TTL，避免大量 Key 同时失效造成缓存雪崩。
- 缓存不可用时只打印日志、不阻断主流程（降级为直接查库）。

## 异常处理

`utils/exception.py` + `utils/exception_handlers.py` 注册了四层处理器，从具体到通用依次捕获：

1. `HTTPException`：业务主动抛出（如 404 新闻不存在、401 无效令牌）
2. `IntegrityError`：数据库约束错误（用户名重复、外键不存在等）→ 400
3. `SQLAlchemyError`：其他数据库错误 → 500
4. `Exception`：兜底 → 500

错误响应同样是 `{code, message, data}` 结构，`code` 与 HTTP 状态码一致。`DEBUG_MODE = True` 时 `data` 里会附带异常类型、详细信息和堆栈，方便调试；**部署到生产环境前应改为 `False`**，避免泄露内部细节。

## 常见问题

**`ModuleNotFoundError: No module named 'routers'`**

启动时没加 `--app-dir src`，或不在 `news_headline_backend` 目录下执行。

**连接 MySQL 报 `Can't connect to MySQL server`**

确认 MySQL 已启动、端口 3306 可访问、`db_conf.py` 中的用户名密码正确，并已执行过 `database.sql`。

**Redis 连接失败 / 接口变慢**

确认 Redis 已启动（`redis-cli ping`）。缓存连接失败不会导致接口报错，只会退化为直接查库。

**前端请求跨域失败**

后端 `main.py` 已开启 `CORSMiddleware` 且 `allow_origins=["*"]`，一般不会跨域。若自行加代理或换端口，请同步修改 `src/config/api.js` 的 `baseURL`。

**端口 8000 已被占用**

换一个端口启动，并同步修改前端 `src/config/api.js` 的 `baseURL`：

```bash
uv run uvicorn main:app --reload --app-dir src --port 8001
```

## 说明

本项目用于学习与实践。前端基于开源模板二次开发，感谢原作者。
