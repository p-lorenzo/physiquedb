"""
PhysiqueDB — Database ORM Models

SQLAlchemy Declarative mapping matching our refined Domain Models.
"""

from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.adapters.database import Base
from app.domain.models import Gender, MuscleTier, EstimateSource


class DBUser(Base):
    """ORM representation of the authenticated PhysiqueDB User."""
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=True) # Nullable to support future SSO users without passwords
    created_at: Mapped[datetime] = mapped_column(default=func.now(), server_default=func.now())

    # Relationships
    images: Mapped[list[DBImage]] = relationship(
        "DBImage", back_populates="user", cascade="all, delete-orphan"
    )
    votes: Mapped[list[DBVote]] = relationship(
        "DBVote", back_populates="voter", cascade="all, delete"
    )


class DBImage(Base):
    """ORM representation of a physique Image."""
    __tablename__ = "images"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    storage_key: Mapped[str] = mapped_column(String(512), nullable=False)
    
    # Anthropological data linked to this specific photo
    age: Mapped[int] = mapped_column(nullable=False)
    gender: Mapped[Gender] = mapped_column(String(50), nullable=False)
    muscle_tier: Mapped[MuscleTier] = mapped_column(String(50), nullable=False)
    height: Mapped[float] = mapped_column(nullable=False)
    weight: Mapped[float] = mapped_column(nullable=False)
    
    current_bf_calculated: Mapped[float | None] = mapped_column(nullable=True)
    uploaded_at: Mapped[datetime] = mapped_column(default=func.now(), server_default=func.now())

    # Relationships
    user: Mapped[DBUser] = relationship("DBUser", back_populates="images")
    votes: Mapped[list[DBVote]] = relationship(
        "DBVote", back_populates="image", cascade="all, delete-orphan"
    )

    __table_args__ = (
        CheckConstraint("age >= 13 AND age <= 120", name="chk_image_age"),
        CheckConstraint("height >= 100.0 AND height <= 250.0", name="chk_image_height"),
        CheckConstraint("weight >= 30.0 AND weight <= 300.0", name="chk_image_weight"),
        CheckConstraint(
            "current_bf_calculated IS NULL OR (current_bf_calculated >= 2.0 AND current_bf_calculated <= 60.0)",
            name="chk_image_bf",
        ),
    )


class DBVote(Base):
    """ORM representation of a single Vote / Estimate cast on a physique image."""
    __tablename__ = "votes"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    image_id: Mapped[UUID] = mapped_column(ForeignKey("images.id", ondelete="CASCADE"), nullable=False)
    voter_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    bf_value: Mapped[float] = mapped_column(nullable=False)
    source: Mapped[EstimateSource] = mapped_column(String(50), nullable=False)
    created_at: Mapped[datetime] = mapped_column(default=func.now(), server_default=func.now())

    # Relationships
    image: Mapped[DBImage] = relationship("DBImage", back_populates="votes")
    voter: Mapped[DBUser] = relationship("DBUser", back_populates="votes")

    __table_args__ = (
        CheckConstraint("bf_value >= 2.0 AND bf_value <= 60.0", name="chk_vote_bf"),
    )
