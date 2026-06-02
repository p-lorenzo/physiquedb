import asyncio
import os
import sys

# Aggiunge backend/ al sys.path per permettere l'importazione di app.*
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.adapters.database import engine, Base
from app.adapters.db_models import DBUser, DBImage, DBBfEstimate

async def reset_db():
    print(f"⚠️  Connessione al database: {engine.url}")
    async with engine.begin() as conn:
        print("🗑️  Cancellazione delle tabelle esistenti...")
        await conn.run_sync(Base.metadata.drop_all)
        print("🏗️  Creazione delle tabelle aggiornate...")
        await conn.run_sync(Base.metadata.create_all)
    print("✅  Reset del database completato con successo!")

if __name__ == "__main__":
    asyncio.run(reset_db())
