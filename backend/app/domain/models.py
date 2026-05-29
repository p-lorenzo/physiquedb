"""
PhysiqueDB — Domain Models

Pure business entities expressed as Pydantic models.
These models are infrastructure-agnostic and represent the core
vocabulary of the PhysiqueDB domain.
"""

from __future__ import annotations

from enum import Enum
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


# ── Value Objects ───────────────────────────────────────

class Gender(str, Enum):
    """Biological sex for physique filtering."""
    MALE = "male"
    FEMALE = "female"


class MuscleTier(str, Enum):
    """
    Qualitative classification of muscular development.
    Used to filter the image pool during the quiz so that
    comparisons are made against similar body types.
    """
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    ELITE = "elite"


# ── Entities ────────────────────────────────────────────

class User(BaseModel):
    """
    Represents a PhysiqueDB user who participates in quizzes
    and/or uploads their own physique images.
    """
    id: UUID = Field(default_factory=uuid4, description="Unique user identifier")
    age: int = Field(..., ge=13, le=120, description="User age in years")
    gender: Gender
    muscle_tier: MuscleTier

    model_config = {"frozen": True}


class Image(BaseModel):
    """
    A physique image stored in the database.
    `current_bf_calculated` is the trimmed-mean BF% derived
    from community votes; None if not yet rated.
    """
    id: UUID = Field(default_factory=uuid4, description="Unique image identifier")
    user_id: UUID = Field(..., description="Owner of this image")
    storage_key: str = Field(..., description="Object key in Cloudflare R2")
    current_bf_calculated: float | None = Field(
        default=None,
        ge=2.0,
        le=60.0,
        description="Trimmed-mean body fat % from community votes",
    )

    model_config = {"frozen": True}
