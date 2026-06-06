import argparse
import asyncio
import base64
import os
import sys
import time
from uuid import uuid4

import httpx

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.adapters.database import async_session_factory, engine
from app.adapters.db_models import Base, DBBfEstimate, DBImage, DBUser
from app.domain.models import EstimateSource, Gender, MuscleTier

# --- CONFIGURATION ---
SD_API_URL = os.getenv("SD_API_URL", "http://127.0.0.1:7860/sdapi/v1/txt2img")
# Default to backend/uploads relative to this script
DEFAULT_UPLOADS_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "uploads")
)
UPLOADS_DIR = os.getenv("UPLOADS_DIR", DEFAULT_UPLOADS_DIR)

# --- FUNZIONI AI ---


def build_prompt(
    gender: Gender, age: int, height: float, weight: float, bf: float, tier: MuscleTier
) -> str:
    gender_str = "man" if gender == Gender.MALE else "woman"
    # Aggiungiamo termini per forzare il full body e inquadratura ampia
    base = (
        f"raw photo, extreme realistic, 8k uhd, dslr, high quality, film grain, Fujifilm XT4. "
        f"full body shot, standing, head to toe, wide angle lens. "
        f"A {age} years old {gender_str}, mirror selfie in a gym locker room. "
    )

    # Definizione dell'abbigliamento per evitare magliette generiche
    attire = (
        "shirtless, topless, muscular torso, wearing gym shorts"
        if gender == Gender.MALE
        else "wearing tight sports bra and fitness shorts, exposing midsection"
    )

    if gender == Gender.MALE:
        if bf < 10.0:
            bf_desc = "shredded, extreme muscle definition, visible vascularity, deep abs, paper thin skin"
        elif bf < 15.0:
            bf_desc = "lean, athletic, defined six pack, clear muscle separation"
        elif bf < 20.0:
            bf_desc = "fit, toned, flat stomach, healthy body fat"
        elif bf < 25.0:
            bf_desc = "average build, soft midsection, slight love handles"
        else:
            bf_desc = "overweight, high body fat, large belly, thick waist"
    else:
        if bf < 16.0:
            bf_desc = "extremely shredded fitness model, visible abs, very lean"
        elif bf < 22.0:
            bf_desc = "lean, toned midsection, athletic fitness shape"
        elif bf < 28.0:
            bf_desc = "healthy fit build, flat stomach, soft curves"
        elif bf < 33.0:
            bf_desc = "soft physique, curvy, slightly chubby"
        else:
            bf_desc = "overweight, high body fat, thick midsection"

    tier_desc = ""
    if tier == MuscleTier.BEGINNER:
        tier_desc = "average muscle mass, natural frame"
    elif tier == MuscleTier.INTERMEDIATE:
        tier_desc = "noticeable muscle mass, wide shoulders, weightlifter build"
    elif tier in [MuscleTier.ADVANCED, MuscleTier.ELITE]:
        tier_desc = "massive bodybuilder physique, huge muscles, heavy muscle density"

    return f"{base} {attire}, {bf_desc}, {tier_desc}. Sharp focus, natural lighting."


async def generate_and_save_image(
    image_id: str, prompt: str, output_dir: str = UPLOADS_DIR
) -> str:
    os.makedirs(output_dir, exist_ok=True)

    # Negative prompt forzato per evitare primi piani e tagli su testa/piedi
    negative_prompt = (
        "face close up, headshot, portrait, cropped head, cropped feet, "
        "shirt, tshirt, clothing on torso, (extra limbs), (deformed hands), (extra fingers), "
        "fused fingers, doubled limbs, cross-eyed, deformed iris, blurry, low quality, "
        "bad anatomy, mutated, missing limbs, watermark, text, signature, drawing, "
        "illustration, 3d render, cartoon, anime, doll"
    )

    payload = {
        "prompt": prompt,
        "negative_prompt": negative_prompt,
        "steps": 35,  # Più step per maggiore dettaglio
        "width": 512,
        "height": 768,
        "cfg_scale": 7.5,
        "sampler_name": "DPM++ 2M SDE Karras",  # Sampler di qualità superiore per realismo
        # Hires. fix: raddoppia la risoluzione e corregge piccoli errori anatomici
        "enable_hr": True,
        "denoising_strength": 0.45,
        "hr_scale": 2,
        "hr_upscaler": "R-ESRGAN 4x+",
    }

    async with httpx.AsyncClient() as client:
        # Aumentiamo ulteriormente il timeout perché Hires fix richiede tempo
        response = await client.post(SD_API_URL, json=payload, timeout=300)
        response.raise_for_status()
        r = response.json()

    image_bytes = base64.b64decode(r["images"][0])
    filename = f"{image_id}.png"
    filepath = os.path.join(output_dir, filename)

    with open(filepath, "wb") as f:
        f.write(image_bytes)

    return filename


# --- SEEDING LOGIC ---


async def seed_fixtures(
    limit: int = None,
    offset: int = 0,
    skip_ai: bool = False,
    overwrite: bool = False,
    specific_combo: dict = None,
):
    print(f"⚠️  Connessione al database: {engine.url}")

    start_time_total = time.perf_counter()
    generation_times = []

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session_factory() as session:
        seeder_email = "seeder@physiquedb.local"

        from sqlalchemy import select

        result = await session.execute(
            select(DBUser).where(DBUser.email == seeder_email)
        )
        seeder = result.scalar_one_or_none()

        if not seeder:
            seeder = DBUser(
                id=uuid4(),
                email=seeder_email,
                is_active=True,
                hashed_password="hashed_placeholder",
            )
            session.add(seeder)
            await session.flush()
            print(f"👤 Creato utente seeder: {seeder.id}")
        else:
            print("👤 Utente seeder già esistente.")

        # 1. Prepariamo le combinazioni
        if specific_combo:
            all_combinations = [specific_combo]
        else:
            heights = [160.0, 175.0, 190.0]
            weights = [60.0, 80.0, 100.0]
            genders = [Gender.MALE, Gender.FEMALE]
            tiers = [
                MuscleTier.BEGINNER,
                MuscleTier.INTERMEDIATE,
                MuscleTier.ADVANCED,
                MuscleTier.ELITE,
            ]

            all_combinations = []
            for gender in genders:
                for tier in tiers:
                    for h in heights:
                        for w in weights:
                            bf_start = 5.0 if gender == Gender.MALE else 12.0
                            bf_end = 40.0 if gender == Gender.MALE else 45.0
                            step = (bf_end - bf_start) / 19

                            for i in range(20):
                                bf = bf_start + (step * i)
                                all_combinations.append(
                                    {
                                        "gender": gender,
                                        "tier": tier,
                                        "h": h,
                                        "w": w,
                                        "bf": round(bf, 1),
                                        "age": 25,
                                    }
                                )

        # 2. Applichiamo Offset e Limit per il batch testing
        total_combos = len(all_combinations)
        end_idx = offset + limit if limit else total_combos
        batch = all_combinations[offset:end_idx]

        print(
            f"🌱 Totale combinazioni in coda: {len(batch)} (su {total_combos} possibili)"
        )

        count = 0
        skipped = 0
        for combo in batch:
            # Controllo esistenza
            if not overwrite:
                # Cerchiamo se esiste già una combinazione identica
                existing_query = (
                    select(DBImage)
                    .join(DBBfEstimate)
                    .where(
                        DBImage.gender == combo["gender"],
                        DBImage.muscle_tier == combo["tier"],
                        DBImage.age == combo["age"],
                        DBImage.height == combo["h"],
                        DBImage.weight == combo["w"],
                        DBBfEstimate.bf_value == combo["bf"],
                        DBBfEstimate.source == EstimateSource.MANUAL_ENTRY,
                    )
                )
                existing_res = await session.execute(existing_query)
                if existing_res.scalars().first() is not None:
                    print(
                        f"⏭️  Combinazione esistente: {combo['gender'].name}, {combo['bf']}% BF - Skip"
                    )
                    skipped += 1
                    continue

            img_id = uuid4()
            start_time_img = time.perf_counter()

            # Generazione immagine
            if not skip_ai:
                prompt = build_prompt(
                    combo["gender"],
                    combo["age"],
                    combo["h"],
                    combo["w"],
                    combo["bf"],
                    combo["tier"],
                )
                print(
                    f"🎨 [{count + 1 + skipped}/{len(batch) + skipped}] Rendering AI per: {combo['gender'].name}, {combo['bf']}% BF...",
                    end="",
                    flush=True,
                )
                try:
                    # Ora usiamo direttamente l'async
                    storage_path = await generate_and_save_image(str(img_id), prompt)
                    img_time = time.perf_counter() - start_time_img
                    generation_times.append(img_time)
                    print(f" ✅ ({img_time:.2f}s)")
                except Exception as e:
                    print(f" ❌ Errore AI per {img_id}: {e}")
                    storage_path = f"https://placehold.co/600x800?text={combo['bf']}%25+BF+(Fallback)"
            else:
                storage_path = f"https://placehold.co/600x800?text={combo['bf']}%25+BF"
                print(
                    f"⏩ [{count + 1 + skipped}/{len(batch) + skipped}] Placeholder per: {combo['bf']}% BF"
                )

            # Inserimento DB
            img = DBImage(
                id=img_id,
                user_id=seeder.id,
                storage_key=storage_path,
                age=combo["age"],
                gender=combo["gender"],
                muscle_tier=combo["tier"],
                height=combo["h"],
                weight=combo["w"],
            )
            estimate = DBBfEstimate(
                id=uuid4(),
                image_id=img_id,
                user_id=seeder.id,
                bf_value=combo["bf"],
                source=EstimateSource.MANUAL_ENTRY,
            )

            session.add(img)
            session.add(estimate)
            count += 1

            # Commit intermedio ogni 5 immagini per sicurezza
            if count % 5 == 0:
                await session.commit()
                print(f"💾 Salvataggio parziale completato ({count} immagini).")

        # Commit finale
        await session.commit()

        total_duration = time.perf_counter() - start_time_total
        print(
            f"\n✅ Seeding completato! Aggiunte {count} immagini ({skipped} saltate)."
        )
        print(f"⏱️  Tempo totale: {total_duration:.2f}s")
        if generation_times:
            avg_time = sum(generation_times) / len(generation_times)
            print(f"📊 Media generazione AI: {avg_time:.2f}s per immagine")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seeder parametrico per PhysiqueDB")
    parser.add_argument(
        "--limit", type=int, help="Numero massimo di immagini", default=None
    )
    parser.add_argument("--offset", type=int, help="Indice di partenza", default=0)
    parser.add_argument("--skip-ai", action="store_true", help="Usa i placeholder")
    parser.add_argument(
        "--overwrite-existing", action="store_true", help="Rigenera anche se esistente"
    )

    # Argomenti per combo specifica
    parser.add_argument("--age", type=int, help="Età per combo specifica")
    parser.add_argument("--bf", type=float, help="Percentuale di Body Fat per combo specifica")
    parser.add_argument("--height", type=float, help="Altezza (cm) per combo specifica")
    parser.add_argument("--weight", type=float, help="Peso (kg) per combo specifica")
    parser.add_argument("--gender", type=str, choices=["m", "f"], help="Genere (m/f)")
    parser.add_argument(
        "--muscle-tier",
        type=str,
        choices=["beginner", "intermediate", "advanced", "elite"],
        help="Livello muscolare",
    )

    args = parser.parse_args()

    # Prepariamo la combo specifica se tutti i campi sono forniti
    specific = None
    if all(
        [args.age, args.bf, args.height, args.weight, args.gender, args.muscle_tier]
    ):
        specific = {
            "age": args.age,
            "bf": args.bf,
            "h": args.height,
            "w": args.weight,
            "gender": Gender.MALE if args.gender == "m" else Gender.FEMALE,
            "tier": MuscleTier[args.muscle_tier.upper()],
        }
        print(f"🎯 Modalità combo specifica attivata: {args.gender}, {args.bf}% BF")

    asyncio.run(
        seed_fixtures(
            limit=args.limit,
            offset=args.offset,
            skip_ai=args.skip_ai,
            overwrite=args.overwrite_existing,
            specific_combo=specific,
        )
    )
