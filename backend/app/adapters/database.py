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
_raw_url = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://physiquedb:physiquedb_dev_password@localhost:5432/physiquedb_dev",
)

# 1. Fix Protocol
if _raw_url.startswith("postgresql://"):
    _raw_url = _raw_url.replace("postgresql://", "postgresql+asyncpg://", 1)

# 2. Strip all query parameters from the URL to avoid asyncpg parsing errors
# We will pass them explicitly in connect_args instead.
DATABASE_URL = _raw_url.split("?")[0] if "?" in _raw_url else _raw_url

# 3. Setup connect_args for SSL
# Neon requires SSL. By passing it here, we avoid issues with URL encoding.
connect_args = {}
if "neon.tech" in DATABASE_URL or "ssl=" in _raw_url or "sslmode=" in _raw_url:
    connect_args["ssl"] = "require"

# ── Async Engine & Sessionmaker ─────────────────────────
engine = create_async_engine(
    DATABASE_URL, echo=False, future=True, connect_args=connect_args, pool_pre_ping=True
)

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
