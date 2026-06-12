"""
PhysiqueDB — Upload Router

Endpoint for the manual upload / contribution flow.
Users can freely upload an image with anthropometric data and
optionally provide their own BF% estimate (e.g. from caliper,
DEXA, bioimpedance, etc.).
"""

from __future__ import annotations

import base64
import os
import secrets
from io import BytesIO
from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from PIL import Image, ImageOps
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.adapters.database import get_db_session
from app.adapters.db_models import DBBfEstimate, DBImage, DBPendingImage, DBUser
from app.adapters.email import ConsoleEmailAdapter
from app.adapters.storage import get_storage_adapter
from app.adapters.vision import CloudflareVisionAdapter, OllamaVisionAdapter
from app.domain.models import EstimateSource, Gender, MuscleTier
from app.domain.ports import ImageAnalysisPort, ImageStoragePort
from app.routers.auth import get_optional_current_user

router = APIRouter(prefix="/api/upload", tags=["upload"])


# ── Dependencies ────────────────────────────────────────


def get_vision_adapter() -> ImageAnalysisPort:
    if os.getenv("ENVIRONMENT") == "local":
        return OllamaVisionAdapter()
    return CloudflareVisionAdapter()


def get_email_adapter_dep():
    return ConsoleEmailAdapter()


# ── Request / Response schemas ──────────────────────────


class UploadCompleteRequest(BaseModel):
    """Payload to finalise a manual upload."""

    email: str
    age: int = Field(..., ge=13, le=120)
    gender: Gender
    height: float = Field(..., ge=100.0, le=250.0)
    weight: float = Field(..., ge=30.0, le=300.0)
    muscle_tier: MuscleTier
    image_base64: str  # Optimized image from upload onboarding
    bf_value: float | None = Field(
        None,
        ge=2.0,
        le=60.0,
        description="Optional user-provided BF% estimate (e.g. from caliper, DEXA, bioimpedance)",
    )


# ── Endpoints ───────────────────────────────────────────


@router.post("/onboarding", status_code=201)
async def upload_onboarding(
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
    Validates and optimizes the uploaded image.
    Does NOT save anything yet.
    Returns the optimized image as base64 to be sent to /api/upload/complete.
    """
    if current_user and current_user.email != email:
        raise HTTPException(
            status_code=403,
            detail="ERR_WRONG_EMAIL",
        )

    # 0. Optimize image (Resize & Compress)
    try:
        raw_data = await image.read()
        with Image.open(BytesIO(raw_data)) as img:
            img = ImageOps.exif_transpose(img)
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")
            max_size = 1280
            if img.width > max_size or img.height > max_size:
                img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
            buffer = BytesIO()
            img.save(buffer, format="JPEG", quality=80, optimize=True)
            image_data = buffer.getvalue()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"ERR_IMAGE_PROCESSING: {str(e)}")

    # 1. Validate image content with AI
    enable_validation = os.getenv("ENABLE_IMAGE_VALIDATION", "true").lower() == "true"
    if enable_validation:
        is_valid, reason = await vision.validate_physique_image(image_data)

        if not is_valid:
            raise HTTPException(
                status_code=400,
                detail=f"ERR_INVALID_IMAGE: {reason}",
            )

    # 2. Return optimized image and confirmation
    image_b64 = base64.b64encode(image_data).decode("utf-8")

    return {
        "status": "validated",
        "optimized_image": f"data:image/jpeg;base64,{image_b64}",
        "message": "MSG_IMAGE_VALIDATED",
    }


@router.post("/complete", status_code=201)
async def complete_upload(
    payload: UploadCompleteRequest,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    storage: Annotated[ImageStoragePort, Depends(get_storage_adapter)],
    email_service: Annotated[ConsoleEmailAdapter, Depends(get_email_adapter_dep)],
    current_user: Annotated[DBUser | None, Depends(get_optional_current_user)],
):
    """
    Atomic persistence: creates User (if needed), uploads Image,
    and optionally saves a manual BF estimate.
    For unauthenticated users, saves as PendingImage and sends
    a verification email — the image is converted on account activation.
    """
    # 1. Decode optimized image
    try:
        _header, encoded = payload.image_base64.split(",", 1)
        image_data = base64.b64decode(encoded)
    except Exception:
        raise HTTPException(status_code=400, detail="ERR_INVALID_IMAGE_FORMAT")

    # 2. Resolve user
    if current_user is not None:
        if current_user.email != payload.email:
            raise HTTPException(
                status_code=403,
                detail="ERR_WRONG_EMAIL",
            )
        user_to_link: DBUser = current_user
    else:
        result = await db.execute(select(DBUser).where(DBUser.email == payload.email))
        existing_user = result.scalar_one_or_none()

        if existing_user:
            user_to_link = existing_user
        else:
            user_to_link = DBUser(
                email=payload.email,
                is_active=False,
                verification_token=secrets.token_urlsafe(32),
            )
            db.add(user_to_link)
            await db.flush()

    # 3. Upload image to R2
    filename = f"{user_to_link.id}/{uuid4()}.jpg"
    storage_key = await storage.save_image(image_data, filename)

    # 4. Save based on authentication status
    is_logged_in = current_user is not None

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

        estimate_id = None
        if payload.bf_value is not None:
            estimate = DBBfEstimate(
                image_id=db_image.id,
                user_id=user_to_link.id,
                bf_value=payload.bf_value,
                source=EstimateSource.MANUAL_ENTRY,
            )
            db.add(estimate)
            await db.flush()
            estimate_id = estimate.id
        image_id = db_image.id
    else:
        pending = DBPendingImage(
            user_id=user_to_link.id,
            storage_key=storage_key,
            age=payload.age,
            gender=payload.gender,
            muscle_tier=payload.muscle_tier,
            height=payload.height,
            weight=payload.weight,
            estimated_bf=payload.bf_value,
            source=EstimateSource.MANUAL_ENTRY,
        )
        db.add(pending)
        await db.flush()
        image_id = None
        estimate_id = None

        # 5. Send appropriate email
        if user_to_link.is_active:
            # existing verified user
            await email_service.send_claim_quiz_email(payload.email, str(pending.id))
        else:
            # new or unverified user
            if user_to_link.verification_token:
                await email_service.send_verification_email(
                    payload.email, user_to_link.verification_token
                )

    return {
        "user_id": user_to_link.id,
        "image_id": image_id,
        "estimate_id": estimate_id,
        "message": (
            "MSG_UPLOAD_COMPLETED_EMAIL"
            if not is_logged_in
            else "MSG_UPLOAD_COMPLETED_PROFILE"
        ),
    }
