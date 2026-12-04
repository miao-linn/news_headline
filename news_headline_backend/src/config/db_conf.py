from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

your_username = 'your_username'
your_password = 'your_password'

async_engine = create_async_engine(
    f'mysql+aiomysql://{your_username}:{your_password}@localhost:3306/news_app?charset=utf8mb4',
    echo=False,
    pool_size=10,
    max_overflow=20
)


Async_Session = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False
)


async def get_db_session():
    db_session = Async_Session()
    try:
        yield db_session
    finally:
        await db_session.close()

