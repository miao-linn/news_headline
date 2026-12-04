from fastapi import FastAPI
from routers import history, news, users, favorite
from fastapi.middleware.cors import CORSMiddleware

from utils.exception_handlers import register_exception_handlers


app = FastAPI()


# 注册异常处理函数
register_exception_handlers(app)

# 允许跨域的来源：只放行明确信任的地址，不要用 "*"
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    # allow_origins=["*"],      # 允许的源, 开发阶段允许所有, 生产环境需要指定
    allow_origins=origins,      # 明确列出允许的源
    allow_credentials=True,     # 允许携带 cookie
    allow_methods=["*"],        # 允许的请求方法
    allow_headers=["*"]         # 允许的请求头
)


@app.get('/')
async def root():
    return {'message': 'Hello World'}

# 挂载/注册路由
app.include_router(news.router)
app.include_router(users.router)
app.include_router(favorite.router)
app.include_router(history.router)
