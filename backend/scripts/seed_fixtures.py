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
# Ora punta al container ComfyUI locale
COMFY_API_URL = os.getenv("COMFY_API_URL", "http://imagen.fisholab.it")
DEFAULT_UPLOADS_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "uploads")
)
UPLOADS_DIR = os.getenv("UPLOADS_DIR", DEFAULT_UPLOADS_DIR)

# File workflow Flux esportato dalla GUI di ComfyUI
WORKFLOW_FILE = os.path.join(os.path.dirname(__file__), "workflow_flux.json")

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
        "mirror selfie in a gym locker room",
        "mirror selfie in a modern home bedroom",
        "mirror selfie in a brightly lit bathroom",
        "standing in a home gym area",
        "mirror selfie in a minimalist living room",
        "standing in front of a neutral gray wall",
        "physique check photo in a fitness studio",
        "mirror selfie in a hotel room",
        "physique check in front of a full-length mirror",
    ]

    STYLES = [
        "spontaneous amateur snapshot, physique update, like an online fitness community forum post on Reddit, r/progresspics, realistic lighting, non-professional photography",
        "scientific body composition study photograph, clinical biometric reference image, front-facing documentary photography, neutral diagnostic lighting, unedited research paper figure",
    ]

    import random

    rng = random.Random(image_id)

    background = rng.choice(BACKGROUNDS)
    style = rng.choice(STYLES)

    ETHNICITIES = [
        "Caucasian",
        "African American",
        "Hispanic",
        "Asian",
        "South Asian",
        "Middle Eastern",
        "Mixed Race",
        "Mediterranean",
        "Scandinavian",
        "Indigenous",
    ]

    MALE_HAIR = [
        "short buzz cut, clean shaven",
        "messy curly hair, short beard",
        "bald head, thick lumberjack beard",
        "slicked back hair, stubble",
        "medium length wavy hair, clean shaven",
        "fade haircut, neatly trimmed goatee",
        "long hair tied in a man bun, stubble",
        "crew cut, mustache",
        "dreadlocks, short beard",
        "short spiky hair, clean shaven",
    ]

    FEMALE_HAIR = [
        "long straight blonde hair",
        "short bob cut brunette hair",
        "curly red hair",
        "messy bun tied up hair",
        "ponytail",
        "braided hair",
        "pixie cut",
        "shoulder length wavy black hair",
        "long dyed pastel pink hair",
        "afro hair",
    ]

    ethnicity = rng.choice(ETHNICITIES)
    hair_style = (
        rng.choice(MALE_HAIR) if gender == Gender.MALE else rng.choice(FEMALE_HAIR)
    )

    # Prompt ottimizzato per Flux (linguaggio naturale, non keyword-heavy)
    base = (
        f"A full body photograph of a {age} years old {ethnicity} {gender_str}, "
        f"{height}cm tall, weighing {weight}kg, with {hair_style}, "
        f"with approximately {bf}% body fat. {background}. "
        f"The photo has {style}."
    )

    attire = (
        "shirtless, topless, wearing gym shorts"
        if gender == Gender.MALE
        else "wearing sports bra and fitness shorts, exposing midsection"
    )

    # Negative prompt per Flux (concetti da evitare)
    negative_prompt = (
        "face close up, headshot, portrait, cropped head, cropped feet, "
        "shirt, tshirt, clothing on torso, extra limbs, deformed hands, extra fingers, "
        "blurry, low quality, watermark, text, signature, drawing, "
        "illustration, 3d render, cartoon, anime, doll"
    )

    if gender == Gender.MALE:
        if bf < 6.0:
            bf_desc = "freakishly peeled, 0% body fat, extremely dry grainy skin, anatomy chart muscle striations, deepest cuts, maximum vascularity, glute striations, bodybuilding stage ready"
        elif bf < 9.0:
            bf_desc = "extremely shredded, deep cut six pack abs, paper thin skin, clear muscle striations, highly vascular, aesthetic fitness model"
        elif bf < 12.0:
            bf_desc = "very lean, clear six pack abs, sharp muscle separation, athletic, aesthetic physique"
        elif bf < 14.0:
            bf_desc = (
                "lean, visible abs, good muscle definition, athletic build, beach body"
            )
        elif bf < 20.0:
            bf_desc = (
                "fit, toned, flat stomach, healthy body fat, slight muscle definition"
            )
        elif bf < 25.0:
            bf_desc = "average build, soft midsection, slight love handles"
        elif bf < 35.0:
            bf_desc = "chubby, overweight, soft belly, high body fat, thick waist, no abs, smooth skin"
            negative_prompt += ", abs, six pack, defined muscles, shredded, muscular, visible veins, athletic, ripped, bodybuilder, bad anatomy"
        else:
            bf_desc = "obese, very high body fat, large round belly, man boobs, thick torso, flabby"
            negative_prompt += ", abs, six pack, defined muscles, shredded, muscular, visible veins, athletic, ripped, bodybuilder, bad anatomy"
    else:
        if bf < 16.0:
            bf_desc = "extremely shredded fitness model, visible abs, very lean"
        elif bf < 22.0:
            bf_desc = "lean, toned midsection, athletic fitness shape"
        elif bf < 28.0:
            bf_desc = "healthy fit build, flat stomach, soft curves"
        elif bf < 33.0:
            bf_desc = "soft physique, curvy, slightly chubby"
        elif bf < 40.0:
            bf_desc = "overweight, high body fat, thick midsection, soft belly"
            negative_prompt += ", abs, six pack, defined muscles, shredded, muscular, ripped, fitness model, bad anatomy"
        else:
            bf_desc = "obese, very high body fat, large belly, thick torso"
            negative_prompt += ", abs, six pack, defined muscles, shredded, muscular, ripped, fitness model, bad anatomy"

    tier_desc = ""
    # Evitiamo di enfatizzare i muscoli se la BF è troppo alta, altrimenti confonde SDXL
    if bf < 25.0:
        if tier == MuscleTier.BEGINNER:
            tier_desc = "average muscle mass, natural frame"
        elif tier == MuscleTier.INTERMEDIATE:
            tier_desc = "noticeable muscle mass, wide shoulders, weightlifter build"
        elif tier in [MuscleTier.ADVANCED, MuscleTier.ELITE]:
            tier_desc = (
                "massive bodybuilder physique, huge muscles, heavy muscle density"
            )
    else:
        if tier in [MuscleTier.ADVANCED, MuscleTier.ELITE]:
            tier_desc = "underlying muscle mass covered by a thick layer of fat, powerlifter build, bulky"

    positive_prompt = (
        f"{base} {attire}, {bf_desc}, {tier_desc}. Natural lighting, sharp focus."
    )
    return positive_prompt, negative_prompt


def _load_workflow() -> dict:
    """
    Carica il workflow Flux dal file JSON e lo converte nel formato API
    accettato da ComfyUI (dict chiave→nodo).
    """
    import json

    with open(WORKFLOW_FILE) as f:
        raw = json.load(f)

    # Se il file è in formato GUI export (chiave "nodes"), converti in API
    if "nodes" in raw:
        api_workflow = {}
        for node in raw["nodes"]:
            node_id = str(node["id"])
            cleaned = {
                k: v
                for k, v in node.items()
                if k
                not in (
                    "id",
                    "pos",
                    "size",
                    "flags",
                    "order",
                    "mode",
                    "color",
                    "bgcolor",
                )
            }
            # Per CLIPTextEncode: sposta il prompt da widgets_values a inputs.text
            node_type = cleaned.get("class_type") or cleaned.get("type", "")
            if node_type == "CLIPTextEncode":
                if "widgets_values" in cleaned and len(cleaned["widgets_values"]) > 0:
                    if "inputs" not in cleaned:
                        cleaned["inputs"] = {}
                    # Non sovrascrivere se inputs.text esiste già
                    if "text" not in cleaned["inputs"]:
                        cleaned["inputs"]["text"] = cleaned["widgets_values"][0]
            api_workflow[node_id] = cleaned
        return api_workflow

    # Già in formato API
    return raw


def _patch_workflow_prompts(
    workflow: dict, positive_prompt: str, negative_prompt: str, seed: int
) -> dict:
    """
    Sostituisce i prompt e il seed nel workflow Flux (formato API).

    Cerca i nodi CLIPTextEncode: quello con titolo 'Positive' riceve il
    positive_prompt. Flux tipicamente ha un solo nodo (usa FluxGuidance).
    Il seed viene patchato in RandomNoise.widgets_values[0].
    """
    import copy

    workflow = copy.deepcopy(workflow)

    # ── Patch CLIPTextEncode ──────────────────────────
    text_encode_nodes = []
    for node_id, node in workflow.items():
        node_type = node.get("class_type") or node.get("type", "")
        if node_type == "CLIPTextEncode":
            node_meta = node.get("_meta", {})
            title = node.get("title", node_meta.get("title", ""))
            text_encode_nodes.append((node_id, node, title))

    if not text_encode_nodes:
        raise RuntimeError("Nessun nodo CLIPTextEncode trovato nel workflow Flux")

    # Identifica il nodo positive (per titolo o primo in ordine)
    pos_id, pos_node = None, None
    for nid, node, title in text_encode_nodes:
        title_lower = title.lower()
        if "positive" in title_lower:
            pos_id, pos_node = nid, node
            break
    if pos_node is None:
        pos_id, pos_node = text_encode_nodes[0][0], text_encode_nodes[0][1]

    # Il prompt può essere in inputs.text o widgets_values[0] (export GUI)
    if "text" in pos_node.get("inputs", {}):
        pos_node["inputs"]["text"] = positive_prompt
    elif "widgets_values" in pos_node and len(pos_node["widgets_values"]) > 0:
        pos_node["widgets_values"][0] = positive_prompt
    print(f"   ✓ Positive prompt → nodo {pos_id}")

    # Se esiste un secondo nodo, usalo come negative
    if len(text_encode_nodes) > 1:
        neg_id, neg_node = None, None
        for nid, node, title in text_encode_nodes:
            title_lower = title.lower()
            if "negative" in title_lower:
                neg_id, neg_node = nid, node
                break
        if neg_node is None and pos_id is not None:
            for nid, node, title in text_encode_nodes:
                if nid != pos_id:
                    neg_id, neg_node = nid, node
                    break
        if neg_node:
            if "text" in neg_node.get("inputs", {}):
                neg_node["inputs"]["text"] = negative_prompt
            elif "widgets_values" in neg_node and len(neg_node["widgets_values"]) > 0:
                neg_node["widgets_values"][0] = negative_prompt
            print(f"   ✓ Negative prompt → nodo {neg_id}")

    # ── Patch Seed (RandomNoise per Flux) ─────────────
    for node_id, node in workflow.items():
        class_type = node.get("class_type", node.get("type", ""))
        if class_type == "RandomNoise":
            if "widgets_values" in node and len(node["widgets_values"]) > 0:
                node["widgets_values"][0] = seed
                print(f"   ✓ Seed={seed} → nodo {node_id} (RandomNoise)")
                break
        elif "Sampler" in class_type:
            if "seed" in node.get("inputs", {}):
                node["inputs"]["seed"] = seed
                print(f"   ✓ Seed={seed} → nodo {node_id} ({class_type})")
                break

    return workflow


async def generate_and_save_image(
    image_id: str, prompt: str, negative_prompt: str, output_dir: str = UPLOADS_DIR
) -> str:
    """
    Genera un'immagine tramite ComfyUI usando il workflow Flux salvato da GUI.
    Carica workflow_flux.json, sostituisce i prompt e il seed, e invia a ComfyUI.
    """
    os.makedirs(output_dir, exist_ok=True)

    # Carica e patcha il workflow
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
                # Il SaveImage è l'ultimo nodo; cerchiamo tra tutti gli output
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
            # Assicuriamoci che il valore bf rispetti il check constraint DB (2.0 - 60.0)
            combo["bf"] = max(2.0, min(60.0, combo["bf"]))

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
                    f"🎨 [{count + 1 + skipped}/{len(batch) + skipped}] Rendering AI per: {combo['gender'].name}, {combo['bf']}% BF...",
                    end="",
                    flush=True,
                )
                try:
                    # Ora usiamo direttamente l'async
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
    parser.add_argument(
        "--test-extremes",
        action="store_true",
        help="Genera 5 combinazioni fisse agli antipodi per testing",
    )

    # Argomenti per combo specifica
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

    # Prepariamo la combo specifica se almeno un campo è fornito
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
        # Imposta default logici per i campi non forniti per completare la combo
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
