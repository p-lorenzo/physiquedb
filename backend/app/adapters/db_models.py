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
from app.domain.models import EstimateSource, Gender, MuscleTier


class DBUser(Base):
    """ORM representation of the authenticated PhysiqueDB User."""

    __tablename__: str = "users"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, index=True
    )
    hashed_password: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )  # Nullable to support pending accounts or future SSO
    is_active: Mapped[bool] = mapped_column(default=False, server_default="false")
    verification_token: Mapped[str | None] = mapped_column(
        String(255), nullable=True, index=True
    )
    password_reset_token: Mapped[str | None] = mapped_column(
        String(255), nullable=True, index=True
    )
    password_reset_expires_at: Mapped[datetime | None] = mapped_column(nullable=True)
    password_reset_requested_at: Mapped[datetime | None] = mapped_column(nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        default=func.now(), server_default=func.now()
    )

    # Relationships
    images: Mapped[list[DBImage]] = relationship(
        "DBImage", back_populates="user", cascade="all, delete-orphan"
    )
    estimates: Mapped[list[DBBfEstimate]] = relationship(
        "DBBfEstimate", back_populates="user", cascade="all, delete"
    )

    @property
    def is_admin(self) -> bool:
        import os
        admin_emails_str = os.environ.get("ADMIN_EMAILS", "")
        admin_emails = [email.strip() for email in admin_emails_str.split(",") if email.strip()]
        return self.email in admin_emails


class DBImage(Base):
    """ORM representation of a physique Image."""

    __tablename__: str = "images"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    storage_key: Mapped[str] = mapped_column(String(512), nullable=False)

    # Anthropological data linked to this specific photo
    age: Mapped[int] = mapped_column(nullable=False)
    gender: Mapped[Gender] = mapped_column(String(50), nullable=False)
    muscle_tier: Mapped[MuscleTier] = mapped_column(String(50), nullable=False)
    height: Mapped[float] = mapped_column(nullable=False)
    weight: Mapped[float] = mapped_column(nullable=False)
    is_ai_generated: Mapped[bool] = mapped_column(default=False, server_default="false")

    uploaded_at: Mapped[datetime] = mapped_column(
        default=func.now(), server_default=func.now()
    )

    # Relationships
    user: Mapped[DBUser] = relationship("DBUser", back_populates="images")
    estimates: Mapped[list[DBBfEstimate]] = relationship(
        "DBBfEstimate", back_populates="image", cascade="all, delete-orphan"
    )

    __table_args__: tuple[CheckConstraint, ...] = (
        CheckConstraint("age >= 13 AND age <= 120", name="chk_image_age"),
        CheckConstraint("height >= 100.0 AND height <= 250.0", name="chk_image_height"),
        CheckConstraint("weight >= 30.0 AND weight <= 300.0", name="chk_image_weight"),
    )


class DBBfEstimate(Base):
    """ORM representation of a single Body Fat % Estimate cast on a physique image."""

    __tablename__: str = "bf_estimates"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    image_id: Mapped[UUID] = mapped_column(
        ForeignKey("images.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    bf_value: Mapped[float] = mapped_column(nullable=False)
    source: Mapped[EstimateSource] = mapped_column(String(50), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        default=func.now(), server_default=func.now()
    )

    # Relationships
    image: Mapped[DBImage] = relationship("DBImage", back_populates="estimates")
    user: Mapped[DBUser] = relationship("DBUser", back_populates="estimates")

    __table_args__: tuple[CheckConstraint, ...] = (
        CheckConstraint("bf_value >= 2.0 AND bf_value <= 60.0", name="chk_estimate_bf"),
    )


class DBPendingImage(Base):
    """
    ORM representation of a pending image upload (Quiz or Manual) that hasn't
    been permanently attached to a profile yet.
    Used for unverified accounts, or existing accounts that haven't claimed
    the upload yet.
    """

    __tablename__: str = "pending_images"

    # The ID itself acts as the secure, unguessable claim token
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )

    storage_key: Mapped[str] = mapped_column(String(512), nullable=False)
    age: Mapped[int] = mapped_column(nullable=False)
    gender: Mapped[Gender] = mapped_column(String(50), nullable=False)
    muscle_tier: Mapped[MuscleTier] = mapped_column(String(50), nullable=False)
    height: Mapped[float] = mapped_column(nullable=False)
    weight: Mapped[float] = mapped_column(nullable=False)

    estimated_bf: Mapped[float | None] = mapped_column(nullable=True)
    source: Mapped[EstimateSource] = mapped_column(
        String(50), nullable=False, default=EstimateSource.QUIZ
    )

    created_at: Mapped[datetime] = mapped_column(
        default=func.now(), server_default=func.now()
    )

    # Relationships
    user: Mapped[DBUser] = relationship("DBUser")

    __table_args__: tuple[CheckConstraint, ...] = (
        CheckConstraint("age >= 13 AND age <= 120", name="chk_pending_image_age"),
        CheckConstraint(
            "height >= 100.0 AND height <= 250.0", name="chk_pending_image_height"
        ),
        CheckConstraint(
            "weight >= 30.0 AND weight <= 300.0", name="chk_pending_image_weight"
        ),
        CheckConstraint(
            "estimated_bf IS NULL OR (estimated_bf >= 2.0 AND estimated_bf <= 60.0)",
            name="chk_pending_image_bf",
        ),
    )
