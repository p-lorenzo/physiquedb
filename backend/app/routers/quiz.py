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
from app.adapters.db_models import DBImage, DBUser
from app.adapters.email import ConsoleEmailAdapter
from app.adapters.storage import CloudflareR2Adapter, LocalStorageAdapter
from app.domain.models import Gender, MuscleTier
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


async def create_quiz_session(payload: QuizSessionRequest) -> QuizSessionResponse:
    """
    Initialise a new Body Fat Estimate quiz session.

    Sets the initial search range based on gender and returns a
    session identifier that the frontend will use for subsequent
    comparison steps.
    """
    # Adaptive initial ranges based on gender (physiological defaults)
    bf_min, bf_max = (4.0, 40.0) if payload.gender == Gender.MALE else (10.0, 48.0)

    session_id = uuid4()

    return QuizSessionResponse(
        session_id=session_id,
        bf_min=bf_min,
        bf_max=bf_max,
        total_steps=10,
        message=(
            f"Sessione quiz creata per {payload.gender.value} "
            f"({payload.muscle_tier.value}), età {payload.age}. "
            f"Range iniziale: {bf_min}%–{bf_max}%."
        ),
    )
