import asyncio
import os
import sys
from uuid import uuid4

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.adapters.database import engine
from app.adapters.db_models import DBUser, DBImage, DBBfEstimate, Base
from app.domain.models import Gender, MuscleTier, EstimateSource

async def seed_fixtures():
    print(f"⚠️  Connessione al database: {engine.url}")
    
    # Per sicurezza ricreiamo tutto lo schema (oppure diamo per scontato che sia già stato creato)
    # Assicuriamoci che le tabelle esistano prima di fare il seeding
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    from app.adapters.database import async_session_factory
    async with async_session_factory() as session:
        # Crea un utente seeder
        seeder_email = "seeder@physiquedb.local"
        
        # Se esiste già, evitiamo duplicati
        from sqlalchemy import select
        result = await session.execute(select(DBUser).where(DBUser.email == seeder_email))
        seeder = result.scalar_one_or_none()
        
        if not seeder:
            seeder = DBUser(
                id=uuid4(),
                email=seeder_email,
                is_active=True,
                hashed_password="hashed_placeholder"
            )
            session.add(seeder)
            await session.flush()
            print(f"👤 Creato utente seeder: {seeder.id}")
        else:
            print("👤 Utente seeder già esistente, procedo all'inserimento delle immagini.")

        # Genera le matrici
        heights = [160.0, 175.0, 190.0]
        weights = [60.0, 80.0, 100.0]
        genders = [Gender.MALE, Gender.FEMALE]
        tiers = [MuscleTier.BEGINNER, MuscleTier.INTERMEDIATE, MuscleTier.ADVANCED, MuscleTier.ELITE]
        
        count = 0
        print("🌱 Generazione delle immagini in corso...")
        
        for gender in genders:
            for tier in tiers:
                for h in heights:
                    for w in weights:
                        # 20 immagini per combo
                        if gender == Gender.MALE:
                            bf_start = 5.0
                            bf_end = 40.0
                        else:
                            bf_start = 12.0
                            bf_end = 45.0
                            
                        step = (bf_end - bf_start) / 19
                        for i in range(20):
                            bf = bf_start + (step * i)
                            bf_rounded = round(bf, 1)
                            img_id = uuid4()
                            img = DBImage(
                                id=img_id,
                                user_id=seeder.id,
                                storage_key=f"https://placehold.co/600x800?text={bf_rounded}%25+BF",
                                age=25,
                                gender=gender,
                                muscle_tier=tier,
                                height=h,
                                weight=w,
                            )
                            estimate = DBBfEstimate(
                                id=uuid4(),
                                image_id=img_id,
                                user_id=seeder.id,
                                bf_value=bf_rounded,
                                source=EstimateSource.MANUAL_ENTRY
                            )
                            session.add(img)
                            session.add(estimate)
                            count += 1
                            
        await session.commit()
        print(f"✅ Seeding completato con successo. Inserite {count} immagini fittizie!")

if __name__ == "__main__":
    asyncio.run(seed_fixtures())
