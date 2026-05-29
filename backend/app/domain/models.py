"""
PhysiqueDB — Domain Models

Pure business entities expressed as Pydantic models.
Enforces strict domain validation for users, images, and votes.
"""

from __future__ import annotations

from enum import Enum
from uuid import UUID, uuid4
from datetime import datetime

from pydantic import BaseModel, Field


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
    QUIZ = "quiz"                      # Computed by completing the PhysiqueDB wizard
    COMMUNITY_VOTE = "community_vote"  # A single peer-to-peer vote on another's image
    MANUAL_ENTRY = "manual_entry"      # Manually declared by the uploader (e.g. Dexa, caliper)


# ── Entities ────────────────────────────────────────────

class User(BaseModel):
    """
    Represents an authenticated PhysiqueDB user.
    Extremely lightweight profile to allow frictionless SSO in the future.
    """
    id: UUID = Field(default_factory=uuid4)
    email: str = Field(..., description="Unique email address")
    created_at: datetime = Field(default_factory=datetime.utcnow)

    model_config = {"frozen": True}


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
    
    # Aggregated rating computed by trimmed-mean of community votes
    current_bf_calculated: float | None = Field(
        default=None,
        ge=2.0,
        le=60.0,
        description="Aggregated body fat % from community votes"
    )
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)

    model_config = {"frozen": True}


class Vote(BaseModel):
    """
    A single Body Fat % estimate/vote cast on a specific image.
    Enforces tracking of the estimate source (Quiz vs Community Peer Vote).
    """
    id: UUID = Field(default_factory=uuid4)
    image_id: UUID = Field(..., description="The target image being evaluated")
    voter_id: UUID = Field(..., description="The user casting the vote/estimate")
    bf_value: float = Field(..., ge=2.0, le=60.0, description="Estimated Body Fat %")
    source: EstimateSource
    created_at: datetime = Field(default_factory=datetime.utcnow)

    model_config = {"frozen": True}
