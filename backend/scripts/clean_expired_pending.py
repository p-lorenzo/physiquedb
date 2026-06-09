import asyncio
import os
import sys
from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv

# Carica le variabili d'ambiente PRIMA di importare i moduli app
if "--staging" in sys.argv:
    load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env.staging"))
else:
    load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env.local"))

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.adapters.database import async_session_factory
from app.adapters.db_models import DBPendingImage, DBUser
from sqlalchemy import delete


async def clean_expired_data():
    print("🧹 Avvio pulizia dati in sospeso scaduti (48h)...")
    cutoff_time = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(hours=48)

    async with async_session_factory() as session:
        # 1. Eliminiamo le immagini in sospeso scadute (non reclamate)
        stmt_images = delete(DBPendingImage).where(
            DBPendingImage.created_at < cutoff_time
        )
        res_images = await session.execute(stmt_images)
        deleted_images = res_images.rowcount

        # 2. Eliminiamo gli account mai verificati scaduti
        # Nota: L'eliminazione in cascata nel DB (ondelete='CASCADE')
        # eliminerà in automatico anche i DBPendingImage legati a questi utenti
        stmt_users = delete(DBUser).where(
            DBUser.is_active == False, DBUser.created_at < cutoff_time
        )
        res_users = await session.execute(stmt_users)
        deleted_users = res_users.rowcount

        await session.commit()

    print(f"✅ Pulizia completata:")
    print(f"   - {deleted_images} immagini in sospeso eliminate")
    print(f"   - {deleted_users} account non verificati eliminati")
    print(
        "💡 Nota: Lo script clean_orphaned_images.py si occuperà di cancellare fisicamente le immagini slegate."
    )


if __name__ == "__main__":
    asyncio.run(clean_expired_data())
