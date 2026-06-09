import asyncio
import os
import sys

# Aggiunge backend/ al sys.path per permettere l'importazione di app.*
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.adapters.database import Base, engine
from app.adapters.db_models import DBBfEstimate, DBImage, DBPendingImage, DBUser
from sqlalchemy import text


async def reset_db():
    print(f"⚠️  Connessione al database: {engine.url}")
    async with engine.begin() as conn:
        print("🗑️  Cancellazione delle tabelle esistenti...")
        # Drop all tables with CASCADE to handle FK dependencies
        await conn.execute(
            text(
                "DROP TABLE IF EXISTS "
                "bf_estimates, images, pending_images, pending_quizzes, users CASCADE"
            )
        )
        print("🏗️  Creazione delle tabelle aggiornate...")
        await conn.run_sync(Base.metadata.create_all)
    print("✅  Reset del database completato con successo!")


if __name__ == "__main__":
    asyncio.run(reset_db())
