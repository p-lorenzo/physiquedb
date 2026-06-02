"""
PhysiqueDB — Quiz Router

Endpoints for the Body Fat Estimate Wizard (adaptive binary search).
Handles quiz session initialisation and step progression.
"""

from __future__ import annotations

import os
import secrets
from typing import Annotated
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, File, Form, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.adapters.database import get_db_session
from app.adapters.db_models import DBImage, DBUser, DBBfEstimate
from app.adapters.email import ConsoleEmailAdapter
from app.adapters.storage import CloudflareR2Adapter, LocalStorageAdapter
from app.domain.models import Gender, MuscleTier, EstimateSource
from app.domain.ports import ImageStoragePort

router = APIRouter(prefix="/api/quiz", tags=["quiz"])


# ── Dependencies ────────────────────────────────────────


def get_storage_adapter() -> ImageStoragePort:
    if os.getenv("ENVIRONMENT") == "local":
        return LocalStorageAdapter()
    return CloudflareR2Adapter()


def get_email_adapter():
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
    db: Annotated[AsyncSession, Depends(get_db_session)],
    storage: Annotated[ImageStoragePort, Depends(get_storage_adapter)],
    email_service: Annotated[ConsoleEmailAdapter, Depends(get_email_adapter)],
):
    """
    Handle the initial onboarding: creates a pending user and uploads the physique image.
    """
    # 1. Check or create pending user
    result = await db.execute(select(DBUser).where(DBUser.email == email))
    db_user = result.scalar_one_or_none()

    if not db_user:
        verification_token = secrets.token_urlsafe(32)
        db_user = DBUser(
            email=email,
            is_active=False,
            verification_token=verification_token,
        )
        db.add(db_user)
        await db.flush()

        # Send verification email (simulated)
        await email_service.send_verification_email(email, verification_token)
    elif db_user.is_active:
        # If user exists and is active, we just proceed with the image upload
        # (In a real app, we might want to check authentication here)
        pass

    # 2. Upload image to R2
    image_data = await image.read()
    filename = f"{db_user.id}/{uuid4()}.jpg"
    storage_key = await storage.save_image(image_data, filename)

    # 3. Create DB record for the image
    db_image = DBImage(
        user_id=db_user.id,
        storage_key=storage_key,
        age=age,
        gender=gender,
        height=height,
        weight=weight,
        muscle_tier=muscle_tier,
    )
    db.add(db_image)
    await db.flush()

    return {
        "user_id": db_user.id,
        "image_id": db_image.id,
        "message": "Onboarding completato. Controlla la tua mail per attivare l'account.",
    }


@router.get("/{image_id}", response_model=CatalogImage)
async def get_quiz_image(
    image_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    storage: Annotated[ImageStoragePort, Depends(get_storage_adapter)]
):
    """
    Ritorna i dettagli dell'immagine target (quella caricata dall'utente).
    """
    result = await db.execute(select(DBImage).where(DBImage.id == image_id))
    target_image = result.scalar_one_or_none()
    
    if not target_image:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Immagine non trovata")
        
    return CatalogImage(
        image_id=target_image.id,
        storage_key=await storage.get_image_url(target_image.storage_key),
        bf_value=0.0
    )

@router.get("/{image_id}/catalog", response_model=list[CatalogImage])
async def get_quiz_catalog(
    image_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    storage: Annotated[ImageStoragePort, Depends(get_storage_adapter)]
):
    """
    Ritorna un catalogo di immagini per la binary search ordinate per BF stimate,
    basate sui dati demografici dell'immagine target.
    """
    # 1. Recupera l'immagine originale per leggerne i parametri
    result = await db.execute(select(DBImage).where(DBImage.id == image_id))
    target_image = result.scalar_one_or_none()
    
    if not target_image:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Immagine non trovata")
        
    # 2. Cerca immagini fittizie compatibili (stesso gender e muscle_tier) 
    # e che abbiano una stima. Evitiamo la stessa immagine target.
    from sqlalchemy.orm import joinedload
    stmt = (
        select(DBImage, DBBfEstimate)
        .join(DBBfEstimate, DBBfEstimate.image_id == DBImage.id)
        .where(
            DBImage.gender == target_image.gender,
            DBImage.muscle_tier == target_image.muscle_tier,
            DBImage.id != target_image.id
        )
        .order_by(DBBfEstimate.bf_value.asc())
    )
    
    catalog_result = await db.execute(stmt)
    
    catalog = []
    # Use a set to prevent multiple images with the exact same BF to clutter the binary search
    seen_bfs = set()
    for img, est in catalog_result.all():
        if est.bf_value not in seen_bfs:
            seen_bfs.add(est.bf_value)
            url = await storage.get_image_url(img.storage_key)
            catalog.append(CatalogImage(
                image_id=img.id,
                storage_key=url,
                bf_value=est.bf_value
            ))
            
    return catalog

@router.post("/{image_id}/estimate", status_code=201)
async def submit_estimate(
    image_id: UUID,
    payload: EstimateRequest,
    db: Annotated[AsyncSession, Depends(get_db_session)]
):
    """
    Salva la stima finale del Body Fat calcolata alla fine della binary search.
    """
    result = await db.execute(select(DBImage).where(DBImage.id == image_id))
    target_image = result.scalar_one_or_none()
    
    if not target_image:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Immagine non trovata")
        
    estimate = DBBfEstimate(
        image_id=target_image.id,
        user_id=target_image.user_id,
        bf_value=payload.bf_value,
        source=EstimateSource.QUIZ
    )
    db.add(estimate)
    await db.flush()
    
    return {"message": "Stima salvata con successo", "estimate_id": estimate.id}
