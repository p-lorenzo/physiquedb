import asyncio
import os
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from sqlalchemy import delete
from app.adapters.database import async_session_factory
from app.adapters.db_models import DBUser, DBPendingQuiz

async def clean_expired_data():
    print("🧹 Avvio pulizia dati in sospeso scaduti (48h)...")
    cutoff_time = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(hours=48)
    
    async with async_session_factory() as session:
        # 1. Eliminiamo i quiz in sospeso scaduti (Caso 2b non reclamati)
        stmt_quizzes = delete(DBPendingQuiz).where(DBPendingQuiz.created_at < cutoff_time)
        res_quizzes = await session.execute(stmt_quizzes)
        deleted_quizzes = res_quizzes.rowcount
        
        # 2. Eliminiamo gli account mai verificati scaduti (Caso 2a)
        # Nota: L'eliminazione in cascata nel DB (ondelete='CASCADE') 
        # eliminerà in automatico anche i DBPendingQuiz legati a questi utenti
        stmt_users = delete(DBUser).where(
            DBUser.is_active == False, 
            DBUser.created_at < cutoff_time
        )
        res_users = await session.execute(stmt_users)
        deleted_users = res_users.rowcount
        
        await session.commit()
        
    print(f"✅ Pulizia completata:")
    print(f"   - {deleted_quizzes} quiz in sospeso eliminati")
    print(f"   - {deleted_users} account non verificati eliminati")
    print("💡 Nota: Lo script clean_orphaned_images.py si occuperà di cancellare fisicamente le immagini slegate.")

if __name__ == "__main__":
    from dotenv import load_dotenv
    if "--staging" in sys.argv:
        load_dotenv(".env.staging")
    else:
        load_dotenv(".env.local")
        
    asyncio.run(clean_expired_data())
