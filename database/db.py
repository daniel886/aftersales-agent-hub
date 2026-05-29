"""Async SQLAlchemy engine + session factory."""
from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncIterator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from config import logger, settings
from .models import Base


def _make_engine(url: str | None = None):
    return create_async_engine(url or settings.DATABASE_URL, future=True, echo=False)


_engine = _make_engine()
_sessionmaker = async_sessionmaker(_engine, expire_on_commit=False, class_=AsyncSession)


def reset_engine() -> None:
    """Re-read DATABASE_URL from settings (used by tests with monkeypatched env)."""
    global _engine, _sessionmaker
    from config import settings as _s
    _engine = _make_engine(_s.DATABASE_URL)
    _sessionmaker = async_sessionmaker(_engine, expire_on_commit=False, class_=AsyncSession)


async def init_db() -> None:
    # Make sure parent dir of sqlite file exists
    url = settings.DATABASE_URL
    if url.startswith("sqlite+aiosqlite:///"):
        path = Path(url.replace("sqlite+aiosqlite:///", "", 1))
        if not path.is_absolute():
            path = Path.cwd() / path
        path.parent.mkdir(parents=True, exist_ok=True)
    async with _engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("SQLite DB initialised at {}", settings.DATABASE_URL)


@asynccontextmanager
async def get_session() -> AsyncIterator[AsyncSession]:
    async with _sessionmaker() as session:
        yield session
