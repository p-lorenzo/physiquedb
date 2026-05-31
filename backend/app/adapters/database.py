"""
PhysiqueDB — Database Adapter

Handles SQLAlchemy asynchronous engine and session configuration.
"""

from __future__ import annotations

import os
from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

# ── Database URL Configuration ──────────────────────────
# Default fallback points to localhost (useful for local execution outside docker container)
_RAW_DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://physiquedb:physiquedb_dev_password@localhost:5432/physiquedb_dev",
)

# Auto-fix for common deployment string issues (e.g. Neon/Render standard strings)
if _RAW_DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = _RAW_DATABASE_URL.replace(
        "postgresql://", "postgresql+asyncpg://", 1
    )
else:
    DATABASE_URL = _RAW_DATABASE_URL

# asyncpg is very strict with query parameters. Let's strip problematic ones like channel_binding
if "channel_binding=" in DATABASE_URL:
    import re

    DATABASE_URL = re.sub(r"[&?]channel_binding=[^&]*", "", DATABASE_URL)
    # Ensure we don't leave a trailing '?' or '&'
    DATABASE_URL = DATABASE_URL.rstrip("?").rstrip("&")


# ── Async Engine & Sessionmaker ─────────────────────────
engine = create_async_engine(DATABASE_URL, echo=False, future=True)

async_session_factory = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


# ── Declarative Base ────────────────────────────────────
class Base(DeclarativeBase):
    """Base class for all SQLAlchemy database models."""

    pass


# ── Dependency ──────────────────────────────────────────
async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency that yields an asynchronous database session.
    Automatically handles committing, rolling back on exception, and closing.
    """
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
