import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import inspect, text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.pool import NullPool

from app.main import app
from app.adapters.database import DATABASE_URL, get_db_session, Base
from app.domain import models  # ensure models are loaded so Base.metadata knows about them

# Motore del DB di test senza pooling per evitare "Future attached to different loop"
test_engine = create_async_engine(DATABASE_URL, poolclass=NullPool)


def _get_missing_user_columns(sync_conn) -> set[str]:
    existing = {column["name"] for column in inspect(sync_conn).get_columns("users")}
    required = {
        "password_reset_token",
        "password_reset_expires_at",
        "password_reset_requested_at",
    }
    return required - existing

@pytest_asyncio.fixture(scope="function")
async def db_session():
    """
    Fornisce una sessione database all'interno di una transazione, con rollback automatico
    a fine test, in modo da isolare i test senza sporcare il database.
    """
    async with test_engine.connect() as conn:
        # Crea le tabelle nel DB in memory per la connessione corrente
        await conn.run_sync(Base.metadata.create_all)
        missing_user_columns = await conn.run_sync(_get_missing_user_columns)
        if "password_reset_token" in missing_user_columns:
            await conn.execute(
                text("ALTER TABLE users ADD COLUMN password_reset_token VARCHAR(255)")
            )
        if "password_reset_expires_at" in missing_user_columns:
            await conn.execute(
                text("ALTER TABLE users ADD COLUMN password_reset_expires_at TIMESTAMP")
            )
        if "password_reset_requested_at" in missing_user_columns:
            await conn.execute(
                text("ALTER TABLE users ADD COLUMN password_reset_requested_at TIMESTAMP")
            )
        await conn.execute(
            text(
                "CREATE INDEX IF NOT EXISTS ix_users_password_reset_token "
                "ON users (password_reset_token)"
            )
        )
        await conn.commit()
        
        transaction = await conn.begin()
        async_session = AsyncSession(conn, expire_on_commit=False, autoflush=False)
        
        yield async_session
        
        await async_session.close()
        await transaction.rollback()


@pytest_asyncio.fixture(scope="function")
async def async_client(db_session: AsyncSession):
    """
    Client HTTP asincrono che effettua l'override di `get_db_session` per usare la sessione isolata.
    """
    def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

    app.dependency_overrides.clear()
