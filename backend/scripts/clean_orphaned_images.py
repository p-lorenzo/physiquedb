import asyncio
import os
import sys
from pathlib import Path
from boto3 import client
from botocore.config import Config
from sqlalchemy import select

# È necessario impostare il path corretto per l'import dei moduli
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.adapters.database import async_session_factory
from app.adapters.db_models import DBImage, DBPendingQuiz

async def clean_orphaned_images():
    print("🔍 Avvio ricerca immagini orfane...")
    
    # 1. Recupera tutte le chiavi valide dal DB (Sia attive che pending)
    async with async_session_factory() as session:
        result_img = await session.execute(select(DBImage.storage_key))
        result_pending = await session.execute(select(DBPendingQuiz.storage_key))
        
        # Usiamo un set per una ricerca iper-veloce O(1)
        valid_keys = set(row[0] for row in result_img.all())
        valid_keys.update(row[0] for row in result_pending.all())
    
    print(f"📊 Chiavi valide presenti nel database: {len(valid_keys)}")

    # 2. Setup client R2
    account_id = os.getenv("R2_ACCOUNT_ID")
    access_key = os.getenv("R2_ACCESS_KEY")
    secret_key = os.getenv("R2_SECRET_KEY")
    bucket = os.getenv("R2_BUCKET_NAME", "physiquedb-images")

    if not all([account_id, access_key, secret_key]):
        print("❌ Credenziali R2 mancanti nelle variabili d'ambiente. Uscita.")
        return

    endpoint_url = f"https://{account_id}.r2.cloudflarestorage.com"
    s3 = client(
        "s3",
        endpoint_url=endpoint_url,
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_key,
        config=Config(signature_version="s3v4"),
        region_name="auto",
    )

    print(f"📡 Scansione degli oggetti nel bucket '{bucket}' in corso...")
    
    # 3. Usa il paginatore per recuperare tutti i file nel bucket
    paginator = s3.get_paginator('list_objects_v2')
    pages = paginator.paginate(Bucket=bucket)
    
    orphans = []
    total_objects = 0
    
    for page in pages:
        if "Contents" in page:
            for obj in page["Contents"]:
                total_objects += 1
                key = obj["Key"]
                # Se la chiave nel bucket non esiste nel database, è orfana
                if key not in valid_keys:
                    orphans.append(key)
    
    print(f"📦 Totale oggetti trovati in R2: {total_objects}")
    print(f"🗑️ Immagini orfane da eliminare: {len(orphans)}")

    if not orphans:
        print("✨ Nessuna immagine orfana trovata. Il bucket è già pulito!")
        return

    print("⏳ Eliminazione in corso...")
    
    # 4. Elimina in lotti da 1000 (limite massimo di S3 delete_objects)
    deleted_count = 0
    for i in range(0, len(orphans), 1000):
        batch = orphans[i:i+1000]
        delete_request = {'Objects': [{'Key': k} for k in batch]}
        response = s3.delete_objects(Bucket=bucket, Delete=delete_request)
        deleted_count += len(response.get('Deleted', []))
        print(f"   -> Eliminati {deleted_count}/{len(orphans)}...")

    print("✅ Pulizia completata con successo!")

if __name__ == "__main__":
    from dotenv import load_dotenv
    
    # Carica l'ambiente corretto in base ai parametri
    if "--staging" in sys.argv:
        load_dotenv(".env.staging")
        print("🔧 Ambiente: STAGING")
    else:
        load_dotenv(".env.local")
        print("💻 Ambiente: LOCALE")
        
    asyncio.run(clean_orphaned_images())
