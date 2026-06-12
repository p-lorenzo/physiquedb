import os
import subprocess
import concurrent.futures
from pathlib import Path
from dotenv import dotenv_values
from boto3 import client
from botocore.config import Config

def get_db_url(url: str) -> str:
    if not url:
        return ""
    return url.replace("postgresql+asyncpg://", "postgresql://")

def sync_database(local_url: str, staging_url: str):
    print("⏳ Avvio sincronizzazione Database...")
    dump_file = "/tmp/physiquedb_dump.sql"
    
    # 1. Dump database locale (utilizzando il container Docker)
    print("   -> 1/2 Creazione del dump dal database locale (tramite Docker)...")
    dump_cmd = [
        "docker", "compose", "-f", "../docker-compose.yml", "exec", "-T", "db",
        "pg_dump", 
        "--no-owner", 
        "--no-privileges", 
        "-d", local_url
    ]
    
    # Esegue pg_dump nel container e salva l'output nel file locale /tmp/physiquedb_dump.sql
    with open(dump_file, "w") as f_out:
        subprocess.run(dump_cmd, stdout=f_out, check=True)
    
    print("   -> Pulizia preventiva dello schema di staging...")
    clean_cmd = [
        "docker", "compose", "-f", "../docker-compose.yml", "exec", "-T", "db",
        "psql", 
        "-d", staging_url, 
        "-c", "DROP SCHEMA public CASCADE; CREATE SCHEMA public;"
    ]
    subprocess.run(clean_cmd, check=True)

    # 2. Restore sul database di staging (sempre usando psql dentro al container Docker)
    print("   -> 2/2 Ripristino del dump sul database di staging (Neon)...")
    restore_cmd = [
        "docker", "compose", "-f", "../docker-compose.yml", "exec", "-T", "db",
        "psql", 
        "-d", staging_url, 
        "-q", # Quiet
        "-v", "ON_ERROR_STOP=1"
    ]
    
    # Esegue psql leggendo dal file dump appena creato
    try:
        with open(dump_file, "r") as f_in:
            subprocess.run(restore_cmd, stdin=f_in, check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Errore durante il ripristino del database. {e}")
        raise
    
    print("✅ Sincronizzazione Database completata con successo!")

def upload_image(s3, bucket, file_path, filename):
    with open(file_path, "rb") as f:
        file_data = f.read()
    s3.put_object(
        Bucket=bucket,
        Key=filename,
        Body=file_data,
        ContentType="image/png" if filename.endswith(".png") else "image/jpeg",
    )
    return filename

def sync_uploads(staging_env: dict):
    print("\n⏳ Avvio sincronizzazione Immagini (Cloudflare R2)...")
    account_id = staging_env.get("R2_ACCOUNT_ID")
    access_key = staging_env.get("R2_ACCESS_KEY")
    secret_key = staging_env.get("R2_SECRET_KEY")
    bucket = staging_env.get("R2_BUCKET_NAME", "physiquedb-images-staging")
    
    if not all([account_id, access_key, secret_key]):
        print("❌ Credenziali R2 mancanti in .env.staging. Sincronizzazione immagini annullata.")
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

    uploads_dir = Path("uploads")
    if not uploads_dir.exists():
        print("❌ Cartella 'uploads' non trovata. Avvia lo script dalla cartella 'backend/'.")
        return

    files = [f for f in uploads_dir.iterdir() if f.is_file() and f.suffix.lower() in [".png", ".jpg", ".jpeg"]]
    print(f"   -> Trovate {len(files)} immagini da caricare. Upload in parallelo (max 10 thread)...")

    uploaded = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        futures = {executor.submit(upload_image, s3, bucket, f, f.name): f for f in files}
        for future in concurrent.futures.as_completed(futures):
            try:
                future.result()
                uploaded += 1
                if uploaded % 100 == 0:
                    print(f"   -> Caricate {uploaded}/{len(files)}...")
            except Exception as e:
                f = futures[future]
                print(f"❌ Errore durante l'upload di {f.name}: {e}")
                
    print("✅ Sincronizzazione Immagini completata con successo!")

if __name__ == "__main__":
    local_env_path = Path(".env.local")
    staging_env_path = Path(".env.staging")

    if not local_env_path.exists() or not staging_env_path.exists():
        print("❌ Assicurati che i file .env.local e .env.staging esistano nella cartella backend.")
        exit(1)

    local_env = dotenv_values(local_env_path)
    staging_env = dotenv_values(staging_env_path)

    local_db_url = get_db_url(local_env.get("DATABASE_URL"))
    staging_db_url = get_db_url(staging_env.get("DATABASE_URL"))

    if not local_db_url or not staging_db_url:
        print("❌ DATABASE_URL mancante in .env.local o .env.staging.")
        exit(1)

    print("🚀 PhysiqueDB Sync: Locale -> Staging")
    print("=" * 40)
    sync_database(local_db_url, staging_db_url)
    sync_uploads(staging_env)
    print("\n🎉 Sincronizzazione Staging completata! L'ambiente di staging ora rispecchia il locale.")
