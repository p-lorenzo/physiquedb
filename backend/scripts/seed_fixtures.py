import argparse
import asyncio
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
# Porta predefinita di ComfyUI è 8188
COMFY_API_URL = os.getenv("COMFY_API_URL", "http://127.0.0.1:8188")
DEFAULT_UPLOADS_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "uploads")
)
UPLOADS_DIR = os.getenv("UPLOADS_DIR", DEFAULT_UPLOADS_DIR)

# --- FUNZIONI AI ---


def build_prompt(
    gender: Gender, age: int, height: float, weight: float, bf: float, tier: MuscleTier, image_id: str
) -> str:
    gender_str = "man" if gender == Gender.MALE else "woman"

    BACKGROUNDS = [
        "mirror selfie in a gym locker room",
        "mirror selfie in a modern home bedroom",
        "mirror selfie in a brightly lit bathroom",
        "standing in a home gym area",
        "mirror selfie in a minimalist living room",
        "standing in front of a neutral gray wall",
        "physique check photo in a fitness studio",
        "mirror selfie in a hotel room",
        "physique check in front of a full-length mirror"
    ]

    STYLES = [
        "spontaneous amateur snapshot, physique update, like an online fitness community forum post on Reddit, r/progresspics, realistic lighting, non-professional photography",
        "scientific body composition study photograph, clinical biometric reference image, front-facing documentary photography, neutral diagnostic lighting, unedited research paper figure"
    ]

    import hashlib
    hash_val = int(hashlib.md5(image_id.encode()).hexdigest(), 16)
    bg_idx = hash_val % len(BACKGROUNDS)
    style_idx = (hash_val // len(BACKGROUNDS)) % len(STYLES)

    background = BACKGROUNDS[bg_idx]
    style = STYLES[style_idx]

    # Prompt ottimizzato per SDXL e RealVisXL
    base = (
        f"raw photo, extreme realistic, dslr, high quality, film grain, Fujifilm XT4. "
        f"full body shot, standing, head to toe, wide angle lens. "
        f"A {age} years old {gender_str} with {bf}% body fat ({bf}% BF), {background}. {style}."
    )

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

    # Negative prompt per SDXL
    negative_prompt = (
        "face close up, headshot, portrait, cropped head, cropped feet, "
        "shirt, tshirt, clothing on torso, (extra limbs), (deformed hands), (extra fingers), "
        "fused fingers, doubled limbs, cross-eyed, deformed iris, blurry, low quality, "
        "bad anatomy, mutated, missing limbs, watermark, text, signature, drawing, "
        "illustration, 3d render, cartoon, anime, doll"
    )

    # Workflow API di ComfyUI ottimizzato per RealVisXL Lightning (6 step, CFG 2.0)
    # Genera nativamente a 768x1152 (verticale ideale per SDXL full-body)
    workflow = {
        "1": {
            "class_type": "CheckpointLoaderSimple",
            "inputs": {
                "ckpt_name": "RealVisXL_V4.0_Lightning.safetensors"
            }
        },
        "2": {
            "class_type": "EmptyLatentImage",
            "inputs": {
                "width": 768,
                "height": 1152,
                "batch_size": 1
            }
        },
        "3": {
            "class_type": "CLIPTextEncode",
            "inputs": {
                "clip": ["1", 1],
                "text": prompt
            }
        },
        "4": {
            "class_type": "CLIPTextEncode",
            "inputs": {
                "clip": ["1", 1],
                "text": negative_prompt
            }
        },
        "5": {
            "class_type": "KSampler",
            "inputs": {
                "seed": int(time.time() * 1000) % 1125899906842624,
                "steps": 6,          # RealVisXL Lightning richiede 4-8 step
                "cfg": 2.0,           # CFG ideale per Lightning (non superare 2.0 per evitare bruciature)
                "sampler_name": "dpmpp_sde",
                "scheduler": "sgm_uniform",
                "denoise": 1.0,
                "model": ["1", 0],
                "positive": ["3", 0],
                "negative": ["4", 0],
                "latent_image": ["2", 0]
            }
        },
        "6": {
            "class_type": "VAEDecode",
            "inputs": {
                "samples": ["5", 0],
                "vae": ["1", 2]
            }
        },
        "7": {
            "class_type": "SaveImage",
            "inputs": {
                "filename_prefix": f"PhysiqueDB_{image_id}",
                "images": ["6", 0]
            }
        }
    }

    client_id = str(uuid4())
    payload = {
        "prompt": workflow,
        "client_id": client_id
    }

    async with httpx.AsyncClient() as client:
        # 1. Invio del workflow a ComfyUI
        response = await client.post(f"{COMFY_API_URL}/prompt", json=payload, timeout=30)
        response.raise_for_status()
        prompt_data = response.json()
        prompt_id = prompt_data["prompt_id"]

        # 2. Polling dell'endpoint /history per attendere il completamento della generazione
        filename = None
        while True:
            await asyncio.sleep(1)
            history_response = await client.get(f"{COMFY_API_URL}/history/{prompt_id}")
            history_response.raise_for_status()
            history = history_response.json()
            
            # Se la chiave prompt_id appare nell'history, l'elaborazione è completata
            if prompt_id in history:
                outputs = history[prompt_id].get("outputs", {})
                save_node_output = outputs.get("7", {})  # Il nostro SaveImage è il nodo "7"
                if "images" in save_node_output:
                    image_info = save_node_output["images"][0]
                    filename = image_info["filename"]
                break

        if not filename:
            raise RuntimeError("Nessuna immagine restituita da ComfyUI")

        # 3. Download dell'immagine generata dall'endpoint /view
        view_params = {
            "filename": filename,
            "subfolder": "",
            "type": "output"
        }
        image_response = await client.get(f"{COMFY_API_URL}/view", params=view_params, timeout=60)
        image_response.raise_for_status()
        image_bytes = image_response.read()

    # Salva localmente il file finale
    filename_local = f"{image_id}.png"
    filepath = os.path.join(output_dir, filename_local)

    with open(filepath, "wb") as f:
        f.write(image_bytes)

    return filename_local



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
                if existing_res.first() is not None:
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
                    str(img_id),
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
