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
COMFY_API_URL = os.getenv("COMFY_API_URL", "http://imagen.fisholab.it")
DEFAULT_UPLOADS_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "uploads")
)
UPLOADS_DIR = os.getenv("UPLOADS_DIR", DEFAULT_UPLOADS_DIR)

# Workflow esportato da ComfyUI con: Workflow → Export (API) per FLUX.2 Klein fp8
WORKFLOW_FILE = os.path.join(os.path.dirname(__file__), "workflow_flux2.json")


# --- FUNZIONI AI ---


def build_prompt(
    gender: Gender,
    age: int,
    height: float,
    weight: float,
    bf: float,
    tier: MuscleTier,
    image_id: str,
) -> tuple[str, str]:
    gender_str = "man" if gender == Gender.MALE else "woman"

    BACKGROUNDS = [
        "a messy bedroom with clothes scattered on the floor and an unmade bed",
        "a standard gym locker room with rows of metal lockers and bright fluorescent lighting",
        "a generic home bathroom with a mirror over the sink and a shower curtain in the background",
        "a dimly lit living room with a couch and a television visible behind the subject",
        "a clean, well-lit modern home gym featuring a squat rack and a rack of dumbbells",
        "a plain white or off-white blank wall with no distinct features or decorations",
        "a cluttered college dorm room with a desk, a laptop, and posters on the walls",
        "a slightly dirty bathroom mirror reflecting tiled walls and a typical shower enclosure",
        "a garage gym setup with a concrete floor, a barbell, and various weight plates scattered around",
    ]

    style = "low quality amateur smartphone photo, posted on reddit, 2 megapixel old camera sensor, grainy, noisy, bad indoor lighting, unposed, headless torso shot, head completely cropped out of the frame, candid unedited mirror selfie, imperfect lighting"

    import random

    rng = random.Random(image_id)
    background = rng.choice(BACKGROUNDS)

    ETHNICITIES = [
        "Caucasian",
        "African American",
        "Hispanic",
        "Asian",
        "Middle Eastern",
        "Mixed Race",
        "Mediterranean",
        "Scandinavian",
        "Indigenous",
    ]

    ethnicity = rng.choice(ETHNICITIES)

    if gender == Gender.MALE:
        attire = "The subject is shirtless and wearing gym shorts."
    else:
        attire = "The subject is wearing a tight sports bra and fitness shorts, fully exposing the midsection."

    if gender == Gender.MALE:
        if bf < 6.0:
            bf_desc = "The physique is extremely lean with very low body fat, showing clear natural muscle definition and visible abs. The skin is completely clean, smooth, and natural-looking without any dark marks, spots, or harsh black lines. Stage-ready athletic build."
        elif bf < 9.0:
            bf_desc = "The physique is very shredded with visible six-pack abs, highly athletic. The skin is perfectly clean, clear, and smooth, with no dark patches, unnatural lines, or discoloration."
        elif bf < 12.0:
            bf_desc = "The physique is very lean, with clear six-pack abs, sharp muscle separation, and an athletic, aesthetic build."
        elif bf < 14.0:
            bf_desc = "The physique is lean with visible abs, good muscle definition, and an athletic beach body."
        elif bf < 20.0:
            bf_desc = "The physique is fit and toned with a flat stomach, a healthy body fat level, and slight muscle definition."
        elif bf < 25.0:
            bf_desc = "The physique is an average build with a soft midsection and slight love handles."
        elif bf < 35.0:
            bf_desc = "The physique is chubby and overweight, featuring a soft belly, high body fat, thick waist, smooth skin, and no visible abs."
        else:
            bf_desc = "The physique is severely obese with extremely high body fat, featuring a large round belly, heavy chest, a thick torso, and noticeable rolls of fat."
    else:
        if bf < 16.0:
            bf_desc = "The physique is extremely lean and fit with very low body fat, visible six-pack abs, and highly defined muscles. The skin is completely clean, smooth, and glowing, with natural texture and no dark marks, spots, or unnatural dark lines."
        elif bf < 22.0:
            bf_desc = "The physique is lean with a toned midsection, an athletic fitness shape, and visible abs."
        elif bf < 28.0:
            bf_desc = "The physique has a healthy fit build with a flat stomach and soft curves."
        elif bf < 33.0:
            bf_desc = "The physique is soft, curvy, and slightly chubby."
        elif bf < 40.0:
            bf_desc = "The physique is overweight with high body fat, a thick midsection, and a soft belly."
        else:
            bf_desc = "The physique is severely obese with extremely high body fat, a large round belly, a very thick torso, and noticeable rolls of fat."

    tier_desc = ""
    if bf < 25.0:
        if tier == MuscleTier.BEGINNER:
            tier_desc = "They have a skinny frame with very thin arms, narrow shoulders, and almost no muscle mass." if bf < 10 else "They have an average, natural amount of muscle mass."
        elif tier == MuscleTier.INTERMEDIATE:
            tier_desc = "They have noticeable muscle mass, wide shoulders, and a weightlifter build."
        elif tier in [MuscleTier.ADVANCED, MuscleTier.ELITE]:
            tier_desc = "They possess a massive IFBB pro bodybuilder physique with huge muscles and extremely heavy muscle density."
    else:
        if tier in [MuscleTier.ADVANCED, MuscleTier.ELITE]:
            tier_desc = "They have a bulky strongman or powerlifter build, where massive underlying muscle mass is covered by a thick layer of fat."

    import json
    
    prompt_data = {
        "image_type": "amateur smartphone photograph",
        "subject": {
            "age": age,
            "gender": gender_str,
            "ethnicity": ethnicity,
            "height_cm": height,
            "weight_kg": weight,
            "body_fat_percentage": bf,
            "attire": attire,
            "physique": {
                "body_fat_description": bf_desc,
                "muscle_mass_description": tier_desc
            }
        },
        "setting": {
            "background": background,
            "lighting": "indoor lighting, unedited"
        },
        "composition": {
            "framing": "headless torso shot, cropped at the neck",
            "details": "head completely cut off from the picture, unposed, candid mirror selfie"
        },
        "camera": {
            "style": "smartphone photography, candid, posted on reddit fitness"
        }
    }

    prompt = json.dumps(prompt_data, indent=2)

    negative_prompt = ""

    return prompt, negative_prompt


def _load_workflow() -> dict:
    """Carica il workflow dal file JSON (formato API export)."""
    import json

    with open(WORKFLOW_FILE) as f:
        return json.load(f)


def _patch_workflow_prompts(
    workflow: dict, positive_prompt: str, negative_prompt: str, seed: int
) -> dict:
    """
    Sostituisce prompt e seed nel workflow (formato API export) per Flux.
    """
    import copy

    workflow = copy.deepcopy(workflow)

    # ── Trova nodi CLIPTextEncode o simili ─────────────────────
    text_nodes = []
    for node_id, node in workflow.items():
        if not isinstance(node, dict):
            continue
        class_type = node.get("class_type", "")
        # FLUX può usare CLIPTextEncode, CLIPTextEncodeFlux, ecc.
        if "CLIPTextEncode" in class_type:
            title = node.get("_meta", {}).get("title", "")
            text_nodes.append((node_id, node, title))

    if not text_nodes:
        raise RuntimeError("Nessun nodo di testo (es. CLIPTextEncode) nel workflow")

    pos_id, pos_node = None, None
    neg_id, neg_node = None, None
    for nid, node, title in text_nodes:
        t = title.lower()
        if "positive" in t and pos_node is None:
            pos_id, pos_node = nid, node
        elif "negative" in t and neg_node is None:
            neg_id, neg_node = nid, node

    if pos_node is None:
        pos_id, pos_node = text_nodes[0][0], text_nodes[0][1]
        if len(text_nodes) > 1:
            neg_id, neg_node = text_nodes[1][0], text_nodes[1][1]

    if pos_node:
        inputs = pos_node.get("inputs", {})
        if "text" in inputs:
            text_val = inputs["text"]
            if isinstance(text_val, list) and len(text_val) == 2:
                target_node_id = str(text_val[0])
                if target_node_id in workflow:
                    workflow[target_node_id]["inputs"]["value"] = positive_prompt
                    print(f"   ✓ Positive prompt → primitive nodo {target_node_id}")
            else:
                inputs["text"] = positive_prompt
                print(f"   ✓ Positive prompt → nodo {pos_id}")
                
        # per nodi flux specifici che hanno clip_l e t5xxl
        if "clip_l" in inputs and isinstance(inputs["clip_l"], str):
            inputs["clip_l"] = positive_prompt
        if "t5xxl" in inputs and isinstance(inputs["t5xxl"], str):
            inputs["t5xxl"] = positive_prompt

        print(f"   ✓ Positive prompt → nodo {pos_id}")

    if neg_node and negative_prompt:
        inputs = neg_node.get("inputs", {})
        if "text" in inputs:
            inputs["text"] = negative_prompt
        print(f"   ✓ Negative prompt → nodo {neg_id}")

    # ── Patch Seed ────────────────────────────────────
    seed_patched = False
    for node_id, node in workflow.items():
        if not isinstance(node, dict):
            continue

        inputs = node.get("inputs", {})
        # Flux usa spesso RandomNoise o KSampler
        for seed_key in ["seed", "noise_seed"]:
            if seed_key in inputs:
                inputs[seed_key] = seed
                print(f"   ✓ Seed={seed} ({seed_key}) → nodo {node_id}")
                seed_patched = True

    if not seed_patched:
        print(
            "   ⚠️ Attenzione: Nessun nodo con 'seed' o 'noise_seed' trovato nel workflow!"
        )

    return workflow


async def generate_and_save_image(
    image_id: str, prompt: str, negative_prompt: str, output_dir: str = UPLOADS_DIR
) -> str:
    """
    Genera un'immagine tramite ComfyUI con il workflow Flux.
    """
    os.makedirs(output_dir, exist_ok=True)

    workflow = _load_workflow()
    seed = int(time.time() * 1000) % 1125899906842624
    workflow = _patch_workflow_prompts(workflow, prompt, negative_prompt, seed)

    client_id = str(uuid4())
    payload = {"prompt": workflow, "client_id": client_id}

    async with httpx.AsyncClient() as client:
        # 1. Invia il workflow a ComfyUI
        response = await client.post(
            f"{COMFY_API_URL}/prompt", json=payload, timeout=30
        )
        response.raise_for_status()
        prompt_data = response.json()
        prompt_id = prompt_data["prompt_id"]

        # 2. Polling dell'history fino al completamento
        filename = None
        while True:
            await asyncio.sleep(1)
            history_response = await client.get(f"{COMFY_API_URL}/history/{prompt_id}")
            history_response.raise_for_status()
            history = history_response.json()

            if prompt_id in history:
                outputs = history[prompt_id].get("outputs", {})
                for node_output in outputs.values():
                    if "images" in node_output:
                        image_info = node_output["images"][0]
                        filename = image_info["filename"]
                        break
                break

        if not filename:
            raise RuntimeError("Nessuna immagine restituita da ComfyUI")

        # 3. Download dell'immagine generata
        view_params = {"filename": filename, "subfolder": "", "type": "output"}
        image_response = await client.get(
            f"{COMFY_API_URL}/view", params=view_params, timeout=60
        )
        image_response.raise_for_status()
        image_bytes = image_response.read()

    # Salva localmente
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
    test_extremes: bool = False,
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
        elif test_extremes:
            print(
                "🚀 Modalità TEST EXTREMES attivata: Generazione di 5 soggetti agli antipodi."
            )
            all_combinations = [
                {
                    "gender": Gender.MALE,
                    "tier": MuscleTier.BEGINNER,
                    "h": 160.0,
                    "w": 60.0,
                    "bf": 5.0,
                    "age": 20,
                },
                {
                    "gender": Gender.MALE,
                    "tier": MuscleTier.ELITE,
                    "h": 190.0,
                    "w": 100.0,
                    "bf": 10.0,
                    "age": 30,
                },
                {
                    "gender": Gender.MALE,
                    "tier": MuscleTier.BEGINNER,
                    "h": 175.0,
                    "w": 100.0,
                    "bf": 60.0,
                    "age": 45,
                },
                {
                    "gender": Gender.FEMALE,
                    "tier": MuscleTier.ADVANCED,
                    "h": 175.0,
                    "w": 80.0,
                    "bf": 15.0,
                    "age": 25,
                },
                {
                    "gender": Gender.FEMALE,
                    "tier": MuscleTier.BEGINNER,
                    "h": 160.0,
                    "w": 90.0,
                    "bf": 50.0,
                    "age": 55,
                },
            ]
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
            combo["bf"] = max(2.0, min(60.0, combo["bf"]))

            if not overwrite:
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

            if not skip_ai:
                pos_prompt, neg_prompt = build_prompt(
                    combo["gender"],
                    combo["age"],
                    combo["h"],
                    combo["w"],
                    combo["bf"],
                    combo["tier"],
                    str(img_id),
                )
                print(
                    f"🎨 [{count + 1 + skipped}/{len(batch) + skipped}] Rendering AI (Flux) per: {combo['gender'].name}, {combo['bf']}% BF..."
                )
                print(f"   📝 Prompt: {pos_prompt}")
                try:
                    storage_path = await generate_and_save_image(
                        str(img_id), pos_prompt, neg_prompt
                    )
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

            img = DBImage(
                id=img_id,
                user_id=seeder.id,
                storage_key=storage_path,
                age=combo["age"],
                gender=combo["gender"],
                muscle_tier=combo["tier"],
                height=combo["h"],
                weight=combo["w"],
                is_ai_generated=True,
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

            if count % 5 == 0:
                await session.commit()
                print(f"💾 Salvataggio parziale completato ({count} immagini).")

        await session.commit()

        total_duration = time.perf_counter() - start_time_total
        print(
            f"\n✅ Seeding completato! Aggiunte {count} immagini ({skipped} saltate)."
        )
        print(f"⏱️  Tempo totale: {total_duration:.2f}s")
        if generation_times:
            avg_time = sum(generation_times) / len(generation_times)
            print(f"📊 Media generazione AI (Flux): {avg_time:.2f}s per immagine")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Seeder parametrico per PhysiqueDB (Flux.1-dev)"
    )
    parser.add_argument(
        "--limit", type=int, help="Numero massimo di immagini", default=None
    )
    parser.add_argument("--offset", type=int, help="Indice di partenza", default=0)
    parser.add_argument("--skip-ai", action="store_true", help="Usa i placeholder")
    parser.add_argument(
        "--overwrite-existing", action="store_true", help="Rigenera anche se esistente"
    )
    parser.add_argument(
        "--test-extremes",
        action="store_true",
        help="Genera 5 combinazioni fisse agli antipodi per testing",
    )

    parser.add_argument("--age", type=int, help="Età per combo specifica")
    parser.add_argument(
        "--bf", type=float, help="Percentuale di Body Fat per combo specifica"
    )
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

    specific_args = [
        args.bf,
        args.height,
        args.weight,
        args.gender,
        args.muscle_tier,
        args.age,
    ]
    specific = None
    if any(arg is not None for arg in specific_args):
        specific = {
            "age": args.age if args.age is not None else 25,
            "bf": args.bf if args.bf is not None else 15.0,
            "h": args.height if args.height is not None else 180.0,
            "w": args.weight if args.weight is not None else 80.0,
            "gender": Gender.MALE if (args.gender or "m") == "m" else Gender.FEMALE,
            "tier": MuscleTier[(args.muscle_tier or "intermediate").upper()],
        }
        print(
            f"🎯 Modalità combo specifica attivata: {specific['gender'].name}, {specific['bf']}% BF"
        )

    asyncio.run(
        seed_fixtures(
            limit=args.limit,
            offset=args.offset,
            skip_ai=args.skip_ai,
            overwrite=args.overwrite_existing,
            specific_combo=specific,
            test_extremes=args.test_extremes,
        )
    )
