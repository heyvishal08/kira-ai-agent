"""
Database engine and async session configuration for KIRA.
Supports both PostgreSQL (with pgvector in production) and SQLite async for local zero-dependency development.
"""

from pathlib import Path
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase
from backend.app.core.config import settings


# Base class for all SQLAlchemy declarative models
class Base(DeclarativeBase):
    pass


# Ensure local sqlite directory exists if using local sqlite
if settings.DATABASE_URL.startswith("sqlite"):
    db_path = settings.DATABASE_URL.replace("sqlite+aiosqlite:///", "")
    if db_path.startswith("./") or db_path.startswith(".\\"):
        parent_dir = Path(db_path).parent
        parent_dir.mkdir(parents=True, exist_ok=True)
    engine_kwargs = {"connect_args": {"check_same_thread": False}}
else:
    engine_kwargs = {"pool_pre_ping": True}

# Create Async Engine
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DATABASE_ECHO,
    **engine_kwargs,
)

# Async Session Factory
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


_db_initialized = False


async def init_db() -> None:
    """Initialize database tables and extensions."""
    global _db_initialized
    import backend.app.models  # noqa: F401 - registers all tables in Base.metadata
    async with engine.begin() as conn:
        # If PostgreSQL, enable pgvector extension if possible
        if settings.is_postgres:
            try:
                from sqlalchemy import text
                await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
            except Exception:
                pass
        # Create all declared tables
        await conn.run_sync(Base.metadata.create_all)
    _db_initialized = True


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for injecting an async database session into FastAPI endpoints."""
    global _db_initialized
    if not _db_initialized:
        await init_db()
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
