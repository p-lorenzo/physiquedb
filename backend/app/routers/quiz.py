"""
PhysiqueDB — Quiz Router

Endpoints for the Body Fat Estimate Wizard (adaptive binary search).
Handles quiz session initialisation and step progression.
"""

from __future__ import annotations

from uuid import UUID, uuid4

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.domain.models import Gender, MuscleTier

router = APIRouter(prefix="/api/quiz", tags=["quiz"])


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


@router.post("/session", response_model=QuizSessionResponse, status_code=201)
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
