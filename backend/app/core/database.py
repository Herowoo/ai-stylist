"""异步数据库引擎和会话管理"""

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings

engine = create_async_engine(settings.DATABASE_URL, echo=settings.DEBUG)
async_session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def get_db() -> AsyncSession:
    """FastAPI 依赖注入：获取数据库会话"""
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db():
    """创建所有表（仅开发用，生产使用 alembic）"""
    async with engine.begin() as conn:
        # 仅在无表时创建，避免覆盖已有数据
        from sqlalchemy import inspect
        tables = await conn.run_sync(lambda sync_conn: inspect(sync_conn).get_table_names())
        if not tables:
            await conn.run_sync(Base.metadata.create_all)
            print("Database tables created")
        else:
            print(f"Database already has tables: {tables}")
