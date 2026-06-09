import asyncio
import os
import sys

# Aggiunge backend/ al sys.path per permettere l'importazione di app.*
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.adapters.database import Base, engine

# Importiamo esplicitamente tutti i modelli in modo che vengano registrati nel Base.metadata
from app.adapters.db_models import DBBfEstimate, DBImage, DBPendingImage, DBUser


async def update_schema():
    print(f"🔄 Connessione al database: {engine.url}")
    async with engine.begin() as conn:
        print("🏗️  Controllo e creazione delle tabelle mancanti...")
        # create_all genera solo le tabelle e gli indici che NON esistono ancora.
        # NON distrugge i dati e NON altera le tabelle esistenti.
        await conn.run_sync(Base.metadata.create_all)
    print("✅ Schema aggiornato con successo (Tabelle mancanti create)!")


if __name__ == "__main__":
    asyncio.run(update_schema())
