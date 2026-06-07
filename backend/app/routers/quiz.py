"""
PhysiqueDB — Quiz Router

Endpoints for the Body Fat Estimate Wizard (adaptive binary search).
Handles quiz session initialisation and step progression.
"""

from __future__ import annotations

import base64
import os
import secrets
from io import BytesIO
from typing import Annotated
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from PIL import Image
from pydantic import BaseModel, Field
from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.adapters.database import get_db_session
from app.adapters.db_models import DBBfEstimate, DBImage, DBUser, DBPendingQuiz
from app.adapters.email import ConsoleEmailAdapter
from app.adapters.storage import CloudflareR2Adapter, LocalStorageAdapter, get_storage_adapter
from app.adapters.vision import CloudflareVisionAdapter, OllamaVisionAdapter
from app.domain.models import EstimateSource, Gender, MuscleTier
from app.domain.ports import ImageAnalysisPort, ImageStoragePort
from app.routers.auth import get_optional_current_user, get_current_user

router = APIRouter(prefix="/api/quiz", tags=["quiz"])


# ── Dependencies ────────────────────────────────────────


def get_vision_adapter() -> ImageAnalysisPort:
    if os.getenv("ENVIRONMENT") == "local":
        return OllamaVisionAdapter()
    return CloudflareVisionAdapter()


def get_email_adapter_dep():
    return ConsoleEmailAdapter()


# ── Request / Response schemas ──────────────────────────


class QuizSessionRequest(BaseModel):
    """Parameters to initialise a new quiz session."""

    gender: Gender
    muscle_tier: MuscleTier
    age: int = Field(..., ge=13, le=120, description="User age in years")
    height: float = Field(..., ge=100.0, le=250.0, description="Height in centimeters")
    weight: float = Field(..., ge=30.0, le=300.0, description="Weight in kilograms")


class QuizSessionResponse(BaseModel):
    """Response after a quiz session is created."""

    session_id: UUID
    bf_min: float = Field(description="Lower bound of the BF% search range")
    bf_max: float = Field(description="Upper bound of the BF% search range")
    total_steps: int = Field(description="Expected number of comparison steps")
    message: str


class CatalogImage(BaseModel):
    image_id: UUID
    storage_key: str
    bf_value: float


class EstimateRequest(BaseModel):
    bf_value: float = Field(..., ge=2.0, le=60.0)

class ClaimQuizRequest(BaseModel):
    claim_token: UUID

class QuizCompleteRequest(BaseModel):
    """Payload to save everything at the end of the quiz."""

    email: str
    age: int
    gender: Gender
    height: float
    weight: float
    muscle_tier: MuscleTier
    image_base64: str  # Optimized image from onboarding
    bf_value: float


# ── Endpoints ───────────────────────────────────────────


@router.get("/health")
async def quiz_health() -> dict[str, str]:
    """Health-check for the quiz subsystem."""
    return {"module": "quiz", "status": "ok"}


@router.post("/onboarding", status_code=201)
async def start_onboarding(
    email: Annotated[str, Form()],
    age: Annotated[int, Form(ge=13, le=120)],
    gender: Annotated[Gender, Form()],
    height: Annotated[float, Form(ge=100.0, le=250.0)],
    weight: Annotated[float, Form(ge=30.0, le=300.0)],
    muscle_tier: Annotated[MuscleTier, Form()],
    image: Annotated[UploadFile, File()],
    vision: Annotated[ImageAnalysisPort, Depends(get_vision_adapter)],
    current_user: Annotated[DBUser | None, Depends(get_optional_current_user)],
):
    """
    Validates and optimizes the image. Does NOT save anything yet.
    Returns the optimized image as base64.
    """
    if current_user and current_user.email != email:
        raise HTTPException(
            status_code=403,
            detail="Non puoi avviare un quiz per un'email diversa dalla tua quando sei loggato."
        )

    # 0. Optimize image (Resize & Compress)
    try:
        raw_data = await image.read()
        with Image.open(BytesIO(raw_data)) as img:
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")
            max_size = 1280
            if img.width > max_size or img.height > max_size:
                img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
            buffer = BytesIO()
            img.save(buffer, format="JPEG", quality=80, optimize=True)
            image_data = buffer.getvalue()
    except Exception as e:
        raise HTTPException(
            status_code=400, detail=f"Errore nel processare l'immagine: {str(e)}"
        )

    # 1. Validate image content with AI
    is_valid, reason = await vision.validate_physique_image(image_data)

    if not is_valid:
        raise HTTPException(
            status_code=400,
            detail=f"Immagine non valida: {reason}. Carica una foto a torso nudo per procedere.",
        )

    # 2. Return optimized image and confirmation
    image_b64 = base64.b64encode(image_data).decode("utf-8")

    return {
        "status": "validated",
        "optimized_image": f"data:image/jpeg;base64,{image_b64}",
        "message": "Immagine validata con successo. Procedi col quiz.",
    }


@router.get("/catalog-query", response_model=list[CatalogImage])
async def get_quiz_catalog_query(
    gender: Gender,
    muscle_tier: MuscleTier,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    storage: Annotated[ImageStoragePort, Depends(get_storage_adapter)],
):
    """
    Ritorna un catalogo di immagini basato sui parametri demografici,
    senza richiedere un image_id pre-esistente.
    """
    stmt = (
        select(DBImage, DBBfEstimate)
        .join(DBBfEstimate, DBBfEstimate.image_id == DBImage.id)
        .where(
            DBImage.gender == gender,
            DBImage.muscle_tier == muscle_tier,
        )
        .order_by(DBBfEstimate.bf_value.asc())
    )

    catalog_result = await db.execute(stmt)

    catalog = []
    seen_bfs = set()
    for img, est in catalog_result.all():
        if est.bf_value not in seen_bfs:
            seen_bfs.add(est.bf_value)
            url = await storage.get_image_url(img.storage_key)
            catalog.append(
                CatalogImage(image_id=img.id, storage_key=url, bf_value=est.bf_value)
            )

    return catalog


@router.post("/complete", status_code=201)
async def complete_quiz(
    payload: QuizCompleteRequest,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    storage: Annotated[ImageStoragePort, Depends(get_storage_adapter)],
    email_service: Annotated[ConsoleEmailAdapter, Depends(get_email_adapter_dep)],
    current_user: Annotated[DBUser | None, Depends(get_optional_current_user)],
):
    """
    Atomic persistence: creates User, uploads Image, and saves BF estimate.
    Handles PendingQuiz for unauthenticated users.
    """
    # 1. Decode optimized image
    try:
        header, encoded = payload.image_base64.split(",", 1)
        image_data = base64.b64decode(encoded)
    except Exception:
        raise HTTPException(status_code=400, detail="Formato immagine non valido")

    is_logged_in = current_user is not None
    user_to_link = current_user

    if is_logged_in and current_user.email != payload.email:
        raise HTTPException(
            status_code=403,
            detail="Non puoi completare un quiz per un'email diversa dalla tua quando sei loggato."
        )

    # 2. Check or create user if not logged in
    if not is_logged_in:
        result = await db.execute(select(DBUser).where(DBUser.email == payload.email))
        existing_user = result.scalar_one_or_none()

        if existing_user:
            user_to_link = existing_user
        else:
            verification_token = secrets.token_urlsafe(32)
            user_to_link = DBUser(
                email=payload.email,
                is_active=False,
                verification_token=verification_token,
            )
            db.add(user_to_link)
            await db.flush()

    # 3. Upload image to R2
    filename = f"{user_to_link.id}/{uuid4()}.jpg"
    storage_key = await storage.save_image(image_data, filename)

    # 4. Associate data based on authentication status
    if is_logged_in:
        db_image = DBImage(
            user_id=user_to_link.id,
            storage_key=storage_key,
            age=payload.age,
            gender=payload.gender,
            height=payload.height,
            weight=payload.weight,
            muscle_tier=payload.muscle_tier,
        )
        db.add(db_image)
        await db.flush()

        estimate = DBBfEstimate(
            image_id=db_image.id,
            user_id=user_to_link.id,
            bf_value=payload.bf_value,
            source=EstimateSource.QUIZ,
        )
        db.add(estimate)
        await db.flush()
        image_id = db_image.id
    else:
        pending = DBPendingQuiz(
            user_id=user_to_link.id,
            storage_key=storage_key,
            age=payload.age,
            gender=payload.gender,
            muscle_tier=payload.muscle_tier,
            height=payload.height,
            weight=payload.weight,
            estimated_bf=payload.bf_value,
        )
        db.add(pending)
        await db.flush()
        image_id = None
        
        # 5. Send appropriate email
        if user_to_link.is_active:
            # existing verified user
            await email_service.send_claim_quiz_email(payload.email, str(pending.id))
        else:
            # new or unverified user
            if user_to_link.verification_token:
                await email_service.send_verification_email(payload.email, user_to_link.verification_token)

    return {
        "user_id": user_to_link.id,
        "image_id": image_id,
        "message": "Quiz completato con successo. Controlla la tua mail per i risultati." if not is_logged_in else "Quiz completato e aggiunto al tuo profilo.",
    }


@router.post("/claim", status_code=200)
async def claim_quiz(
    payload: ClaimQuizRequest,
    current_user: Annotated[DBUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db_session)],
):
    """
    Claims a pending quiz and moves it to the user's permanent profile.
    """
    result = await db.execute(
        select(DBPendingQuiz).where(DBPendingQuiz.id == payload.claim_token)
    )
    pending = result.scalar_one_or_none()
    
    if not pending:
        raise HTTPException(status_code=404, detail="Quiz non trovato o già riscattato.")
        
    if pending.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Non sei autorizzato a riscattare questo quiz.")
        
    db_image = DBImage(
        user_id=current_user.id,
        storage_key=pending.storage_key,
        age=pending.age,
        gender=pending.gender,
        height=pending.height,
        weight=pending.weight,
        muscle_tier=pending.muscle_tier,
    )
    db.add(db_image)
    await db.flush()
    
    estimate = DBBfEstimate(
        image_id=db_image.id,
        user_id=current_user.id,
        bf_value=pending.estimated_bf,
        source=EstimateSource.QUIZ,
    )
    db.add(estimate)
    
    await db.delete(pending)
    await db.flush()
    
    return {"message": "Quiz riscattato con successo", "image_id": db_image.id}



@router.get("/{image_id}", response_model=CatalogImage)
async def get_quiz_image(
    image_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    storage: Annotated[ImageStoragePort, Depends(get_storage_adapter)],
):
    """
    Ritorna i dettagli dell'immagine target (quella caricata dall'utente).
    """
    result = await db.execute(select(DBImage).where(DBImage.id == image_id))
    target_image = result.scalar_one_or_none()

    if not target_image:
        raise HTTPException(status_code=404, detail="Immagine non trovata")

    return CatalogImage(
        image_id=target_image.id,
        storage_key=await storage.get_image_url(target_image.storage_key),
        bf_value=0.0,
    )


@router.get("/{image_id}/catalog", response_model=list[CatalogImage])
async def get_quiz_catalog(
    image_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    storage: Annotated[ImageStoragePort, Depends(get_storage_adapter)],
):
    """
    Ritorna un catalogo di immagini per la binary search ordinate per BF stimate,
    basate sui dati demografici dell'immagine target.
    """
    # 1. Recupera l'immagine originale per leggerne i parametri
    result = await db.execute(select(DBImage).where(DBImage.id == image_id))
    target_image = result.scalar_one_or_none()

    if not target_image:
        raise HTTPException(status_code=404, detail="Immagine non trovata")

    # 2. Cerca immagini fittizie compatibili (stesso gender e muscle_tier)
    stmt = (
        select(DBImage, DBBfEstimate)
        .join(DBBfEstimate, DBBfEstimate.image_id == DBImage.id)
        .where(
            DBImage.gender == target_image.gender,
            DBImage.muscle_tier == target_image.muscle_tier,
            DBImage.id != target_image.id,
        )
        .order_by(DBBfEstimate.bf_value.asc())
    )

    catalog_result = await db.execute(stmt)

    catalog = []
    seen_bfs = set()
    for img, est in catalog_result.all():
        if est.bf_value not in seen_bfs:
            seen_bfs.add(est.bf_value)
            url = await storage.get_image_url(img.storage_key)
            catalog.append(
                CatalogImage(image_id=img.id, storage_key=url, bf_value=est.bf_value)
            )

    return catalog


@router.post("/{image_id}/estimate", status_code=201)
async def submit_estimate(
    image_id: UUID,
    payload: EstimateRequest,
    db: Annotated[AsyncSession, Depends(get_db_session)],
):
    """
    Salva la stima finale del Body Fat calcolata alla fine della binary search.
    """
    result = await db.execute(select(DBImage).where(DBImage.id == image_id))
    target_image = result.scalar_one_or_none()

    if not target_image:
        raise HTTPException(status_code=404, detail="Immagine non trovata")

    estimate = DBBfEstimate(
        image_id=target_image.id,
        user_id=target_image.user_id,
        bf_value=payload.bf_value,
        source=EstimateSource.QUIZ,
    )
    db.add(estimate)
    await db.flush()

    return {"message": "Stima salvata con successo", "estimate_id": estimate.id}
