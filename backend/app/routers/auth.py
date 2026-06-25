"""
PhysiqueDB — Authentication Router & Dependencies

Handles user registration, login, and authenticated route dependencies.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Annotated, ClassVar
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.adapters.database import get_db_session
from app.adapters.db_models import DBBfEstimate, DBImage, DBPendingImage, DBUser
from app.adapters.email import ResendEmailAdapter
from app.adapters.storage import get_storage_adapter
from app.core.security import (
    create_access_token,
    create_password_reset_token,
    decode_access_token,
    get_password_hash,
    get_password_reset_expiry,
    verify_password,
)
from app.domain.models import EstimateSource
from app.domain.ports import EmailPort, ImageStoragePort

router = APIRouter(prefix="/api/auth", tags=["auth"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/login")

PASSWORD_RESET_EMAIL_SENT_IF_ACCOUNT_EXISTS = (
    "PASSWORD_RESET_EMAIL_SENT_IF_ACCOUNT_EXISTS"
)
ERR_INVALID_PASSWORD_RESET_TOKEN = "ERR_INVALID_PASSWORD_RESET_TOKEN"


# ── Schemas ─────────────────────────────────────────────


class UserRegisterRequest(BaseModel):
    """Payload to register a new lightweight user (SSO-ready)."""

    email: EmailStr
    password: str = Field(..., min_length=8, description="Password (min 8 chars)")


class UserResponse(BaseModel):
    """User profile data returned to client."""

    id: UUID
    email: str
    is_active: bool
    is_admin: bool

    model_config: ClassVar[ConfigDict] = {"from_attributes": True}


class UserActivateRequest(BaseModel):
    """Payload to activate an account via verification token."""

    token: str
    password: str = Field(..., min_length=8, description="Password (min 8 chars)")


class ForgotPasswordRequest(BaseModel):
    """Payload to request a password recovery link."""

    email: EmailStr


class ForgotPasswordResponse(BaseModel):
    """Neutral response returned for password recovery requests."""

    detail: str


class ResetPasswordRequest(BaseModel):
    """Payload to reset a password via recovery token."""

    token: str = Field(..., min_length=16)
    password: str = Field(..., min_length=8, description="Password (min 8 chars)")


class TokenResponse(BaseModel):
    """Response returned upon successful authentication."""

    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class UserHistoryResponse(BaseModel):
    """Response representing a history item for the authenticated user."""

    estimate_id: UUID
    bf_value: float
    source: str
    created_at: datetime
    image_id: UUID
    image_url: str
    age: int
    gender: str
    height: float
    weight: float
    muscle_tier: str
    is_ai_generated: bool


# ── Dependencies ────────────────────────────────────────


def get_email_adapter_dep() -> EmailPort:
    """Return the configured email adapter."""
    return ResendEmailAdapter()


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[AsyncSession, Depends(get_db_session)],
) -> DBUser:
    """
    Dependency that decodes the incoming JWT token and resolves
    the authenticated DBUser. Throws 401 if invalid.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="ERR_INVALID_TOKEN",
        headers={"WWW-Authenticate": "Bearer"},
    )

    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception

    sub = payload.get("sub")
    if not isinstance(sub, str):
        raise credentials_exception
    email = sub

    # Query the user in the database
    result = await db.execute(select(DBUser).where(DBUser.email == email))
    db_user = result.scalar_one_or_none()

    if db_user is None:
        raise credentials_exception

    return db_user


async def get_optional_current_user(
    token: str | None = Depends(
        OAuth2PasswordBearer(tokenUrl="api/auth/login", auto_error=False)
    ),
    db: AsyncSession = Depends(get_db_session),
) -> DBUser | None:
    """
    Dependency that optionally decodes the incoming JWT token.
    Returns the DBUser if valid, None if not provided or invalid.
    """
    if not token:
        return None

    try:
        payload = decode_access_token(token)
        if payload is None:
            return None

        sub = payload.get("sub")
        if not isinstance(sub, str):
            return None

        result = await db.execute(select(DBUser).where(DBUser.email == sub))
        return result.scalar_one_or_none()
    except Exception:
        return None


# ── Endpoints ───────────────────────────────────────────


@router.post("/register", response_model=UserResponse, status_code=201)
async def register(
    payload: UserRegisterRequest,
    db: Annotated[AsyncSession, Depends(get_db_session)],
) -> DBUser:
    """
    Register a new user account with secure password hashing.
    Minimal profile (email+password).
    """
    # Check if user already exists
    existing_user = await db.execute(
        select(DBUser).where(DBUser.email == payload.email)
    )
    if existing_user.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ERR_USER_EXISTS",
        )

    # Hash the password and create DB record
    hashed_pwd = get_password_hash(payload.password)
    db_user = DBUser(
        email=payload.email,
        hashed_password=hashed_pwd,
    )

    db.add(db_user)
    await db.flush()  # Populates id and timestamps

    return db_user


@router.post("/login", response_model=TokenResponse)
async def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Annotated[AsyncSession, Depends(get_db_session)],
) -> dict[str, object]:
    """
    Authenticate user via credentials and return JWT Access Token.
    Compatible with Swagger/OAuth2 standard password flows.
    """
    # Find user
    result = await db.execute(select(DBUser).where(DBUser.email == form_data.username))
    db_user = result.scalar_one_or_none()

    if (
        not db_user
        or not db_user.hashed_password
        or not verify_password(form_data.password, db_user.hashed_password)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="ERR_INVALID_CREDENTIALS",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not db_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="ERR_ACCOUNT_INACTIVE",
        )

    # Generate JWT
    access_token = create_access_token(data={"sub": db_user.email})

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": db_user,
    }


@router.post("/forgot-password", response_model=ForgotPasswordResponse)
async def forgot_password(
    payload: ForgotPasswordRequest,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    email_service: Annotated[EmailPort, Depends(get_email_adapter_dep)],
) -> dict[str, str]:
    """
    Request a password reset link without revealing whether the account exists.
    """
    neutral_response = {"detail": PASSWORD_RESET_EMAIL_SENT_IF_ACCOUNT_EXISTS}
    result = await db.execute(select(DBUser).where(DBUser.email == str(payload.email)))
    db_user = result.scalar_one_or_none()

    if db_user is None:
        return neutral_response

    reset_token = create_password_reset_token()
    db_user.password_reset_token = reset_token
    db_user.password_reset_expires_at = get_password_reset_expiry()
    db_user.password_reset_requested_at = datetime.now(timezone.utc)
    await db.flush()

    await email_service.send_password_reset_email(db_user.email, reset_token)
    return neutral_response


@router.post("/reset-password", response_model=UserResponse)
async def reset_password(
    payload: ResetPasswordRequest,
    db: Annotated[AsyncSession, Depends(get_db_session)],
) -> DBUser:
    """
    Reset a user's password and reactivate the account using a valid reset token.
    """
    result = await db.execute(
        select(DBUser).where(DBUser.password_reset_token == payload.token)
    )
    db_user = result.scalar_one_or_none()

    if not db_user or not db_user.password_reset_expires_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=ERR_INVALID_PASSWORD_RESET_TOKEN,
        )

    expires_at = db_user.password_reset_expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if expires_at <= datetime.now(timezone.utc):
        db_user.password_reset_token = None
        db_user.password_reset_expires_at = None
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=ERR_INVALID_PASSWORD_RESET_TOKEN,
        )

    db_user.hashed_password = get_password_hash(payload.password)
    db_user.is_active = True
    db_user.password_reset_token = None
    db_user.password_reset_expires_at = None

    await db.flush()
    return db_user


@router.post("/activate", response_model=UserResponse)
async def activate_account(
    payload: UserActivateRequest,
    db: Annotated[AsyncSession, Depends(get_db_session)],
) -> DBUser:
    """
    Activate a pending account using a verification token and setting a password.
    """
    result = await db.execute(
        select(DBUser).where(DBUser.verification_token == payload.token)
    )
    db_user = result.scalar_one_or_none()

    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ERR_INVALID_VERIFICATION_TOKEN",
        )

    # Set password and activate
    db_user.hashed_password = get_password_hash(payload.password)
    db_user.is_active = True
    db_user.verification_token = None  # Burn the token

    # Convert all pending images for this user
    pending_result = await db.execute(
        select(DBPendingImage).where(DBPendingImage.user_id == db_user.id)
    )
    pending_images = pending_result.scalars().all()

    for pending in pending_images:
        db_image = DBImage(
            user_id=db_user.id,
            storage_key=pending.storage_key,
            age=pending.age,
            gender=pending.gender,
            height=pending.height,
            weight=pending.weight,
            muscle_tier=pending.muscle_tier,
        )
        db.add(db_image)
        await db.flush()  # To get db_image.id

        if pending.estimated_bf is not None:
            estimate = DBBfEstimate(
                image_id=db_image.id,
                user_id=db_user.id,
                bf_value=pending.estimated_bf,
                source=pending.source,
            )
            db.add(estimate)
        await db.delete(pending)

    await db.flush()

    return db_user


@router.get("/me", response_model=UserResponse)
async def get_my_profile(
    current_user: Annotated[DBUser, Depends(get_current_user)],
) -> DBUser:
    """
    Get the authenticated user's profile.
    """
    return current_user


@router.get("/me/history", response_model=list[UserHistoryResponse])
async def get_my_history(
    current_user: Annotated[DBUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db_session)],
    storage: Annotated[ImageStoragePort, Depends(get_storage_adapter)],
) -> list[dict[str, object]]:
    """
    Get the authenticated user's history of BF estimates and associated images.
    """
    stmt = (
        select(DBBfEstimate, DBImage)
        .join(DBImage, DBImage.id == DBBfEstimate.image_id)
        .where(DBBfEstimate.user_id == current_user.id)
        .where(DBImage.user_id == current_user.id)
        .order_by(DBBfEstimate.created_at.desc())
    )
    result = await db.execute(stmt)
    rows = result.all()

    history = []
    for est, img in rows:
        image_url = await storage.get_image_url(img.storage_key)
        history.append(
            {
                "estimate_id": est.id,
                "bf_value": est.bf_value,
                "source": est.source,
                "created_at": est.created_at,
                "image_id": img.id,
                "image_url": image_url,
                "age": img.age,
                "gender": img.gender,
                "height": img.height,
                "weight": img.weight,
                "muscle_tier": img.muscle_tier,
                "is_ai_generated": img.is_ai_generated,
            }
        )
    return history


@router.delete("/me/history/{image_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_history_item(
    image_id: UUID,
    current_user: Annotated[DBUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db_session)],
):
    """
    Delete a specific image from the user's history.
    Cascade deletes associated DBBfEstimate records automatically.
    The physical file on S3/Cloudflare will be deleted later by the cron job.
    """
    result = await db.execute(
        select(DBImage).where(
            DBImage.id == image_id, DBImage.user_id == current_user.id
        )
    )
    db_image = result.scalar_one_or_none()

    if not db_image:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="ERR_IMAGE_NOT_FOUND"
        )

    await db.delete(db_image)
    await db.commit()
    return None


@router.get("/me/votes", response_model=list[UserHistoryResponse])
async def get_my_votes(
    current_user: Annotated[DBUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db_session)],
    storage: Annotated[ImageStoragePort, Depends(get_storage_adapter)],
) -> list[dict[str, object]]:
    """
    Get the authenticated user's history of community votes.
    """
    stmt = (
        select(DBBfEstimate, DBImage)
        .join(DBImage, DBImage.id == DBBfEstimate.image_id)
        .where(DBBfEstimate.user_id == current_user.id)
        .where(DBBfEstimate.source == EstimateSource.COMMUNITY_VOTE)
        .order_by(DBBfEstimate.created_at.desc())
    )
    result = await db.execute(stmt)
    rows = result.all()

    history = []
    for est, img in rows:
        image_url = await storage.get_image_url(img.storage_key)
        history.append(
            {
                "estimate_id": est.id,
                "bf_value": est.bf_value,
                "source": est.source,
                "created_at": est.created_at,
                "image_id": img.id,
                "image_url": image_url,
                "age": img.age,
                "gender": img.gender,
                "height": img.height,
                "weight": img.weight,
                "muscle_tier": img.muscle_tier,
                "is_ai_generated": img.is_ai_generated,
            }
        )
    return history


@router.delete("/me/votes/{estimate_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_vote(
    estimate_id: UUID,
    current_user: Annotated[DBUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db_session)],
):
    """
    Delete a specific community vote made by the user.
    """
    result = await db.execute(
        select(DBBfEstimate).where(
            DBBfEstimate.id == estimate_id,
            DBBfEstimate.user_id == current_user.id,
            DBBfEstimate.source == EstimateSource.COMMUNITY_VOTE,
        )
    )
    db_estimate = result.scalar_one_or_none()

    if not db_estimate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="ERR_VOTE_NOT_FOUND"
        )

    await db.delete(db_estimate)
    await db.commit()
    return None
