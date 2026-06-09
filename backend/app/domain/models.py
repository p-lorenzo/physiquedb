"""
PhysiqueDB — Domain Models

Pure business entities expressed as Pydantic models.
Enforces strict domain validation for users, images, and estimates.
"""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import ClassVar
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field

# ── Value Objects & Enums ───────────────────────────────


class Gender(str, Enum):
    """Biological sex for physique filtering."""

    MALE = "male"
    FEMALE = "female"


class MuscleTier(str, Enum):
    """
    Qualitative classification of muscular development.
    Used to partition reference image pools.
    """

    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    ELITE = "elite"


class EstimateSource(str, Enum):
    """
    The source or acquisition method of a Body Fat % estimate.
    Allows tracking the origin of estimates to gauge their reliability.
    """

    QUIZ = "quiz"  # Computed by completing the PhysiqueDB wizard
    COMMUNITY_VOTE = "community_vote"  # A single peer-to-peer vote on another's image
    MANUAL_ENTRY = (
        "manual_entry"  # Manually declared by the uploader (e.g. Dexa, caliper)
    )


# ── Entities ────────────────────────────────────────────


class User(BaseModel):
    """
    Represents an authenticated PhysiqueDB user.
    Extremely lightweight profile to allow frictionless SSO in the future.
    """

    id: UUID = Field(default_factory=uuid4)
    email: str = Field(..., description="Unique email address")
    full_name: str | None = Field(None, description="Optional display name")
    is_active: bool = Field(
        False, description="Whether the user has verified their email"
    )
    verification_token: str | None = Field(
        None, description="Token for email verification/password setup"
    )
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    model_config: ClassVar[ConfigDict] = {"frozen": True}


class Image(BaseModel):
    """
    An individual physique photo uploaded by a user.
    Stores the specific anthropological parameters at the time the photo was taken,
    since the user's body changes over time.
    """

    id: UUID = Field(default_factory=uuid4)
    user_id: UUID = Field(..., description="The owner/uploader of the image")
    storage_key: str = Field(..., description="Object key in Cloudflare R2")

    # Anthropological parameters at the moment of the photo
    age: int = Field(..., ge=13, le=120, description="Age in years")
    gender: Gender
    muscle_tier: MuscleTier
    height: float = Field(..., ge=100.0, le=250.0, description="Height in centimeters")
    weight: float = Field(..., ge=30.0, le=300.0, description="Weight in kilograms")

    uploaded_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    model_config: ClassVar[ConfigDict] = {"frozen": True}


class BfEstimate(BaseModel):
    """
    A single Body Fat % estimate cast on a specific image.
    Enforces tracking of the estimate source (Quiz, Community Peer Vote, or Manual Entry).
    """

    id: UUID = Field(default_factory=uuid4)
    image_id: UUID = Field(..., description="The target image being evaluated")
    user_id: UUID = Field(..., description="The user providing the estimate")
    bf_value: float = Field(..., ge=2.0, le=60.0, description="Estimated Body Fat %")
    source: EstimateSource
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    model_config: ClassVar[ConfigDict] = {"frozen": True}


class PendingImage(BaseModel):
    """
    A pending upload (quiz or manual) that hasn't been permanently saved yet.
    Used to prevent data pollution on existing accounts, or to store data for
    unverified accounts until they confirm their email.
    The ID of this model serves as the secure 'claim_token'.
    """

    id: UUID = Field(default_factory=uuid4)
    user_id: UUID = Field(
        ..., description="The user (active or inactive) this belongs to"
    )

    # Image data
    storage_key: str = Field(..., description="Object key in Cloudflare R2")
    age: int = Field(..., ge=13, le=120)
    gender: Gender
    muscle_tier: MuscleTier
    height: float = Field(..., ge=100.0, le=250.0)
    weight: float = Field(..., ge=30.0, le=300.0)

    # Estimate data
    estimated_bf: float | None = Field(
        None, ge=2.0, le=60.0, description="The computed or manually entered Body Fat %"
    )
    source: EstimateSource = Field(..., description="How the estimate was obtained")

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    model_config: ClassVar[ConfigDict] = {"frozen": True}
