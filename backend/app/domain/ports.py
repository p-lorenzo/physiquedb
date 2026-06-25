"""
PhysiqueDB — Domain Ports (Hexagonal Architecture)

Abstract interfaces that define the contracts between the domain
layer and the infrastructure layer. Concrete adapters implement
these ports and are injected at runtime via FastAPI's dependency
injection system.
"""

from __future__ import annotations

from abc import ABC, abstractmethod


class ImageStoragePort(ABC):
    """
    Port for persisting physique images to an object-storage backend.

    Any adapter (Cloudflare R2, AWS S3, local filesystem) must implement
    this interface so the domain remains infrastructure-agnostic.
    """

    @abstractmethod
    async def save_image(self, file_data: bytes, filename: str) -> str:
        """
        Persist raw image bytes and return the object key / identifier.
        """
        ...

    @abstractmethod
    async def get_image_url(self, storage_key: str) -> str:
        """
        Return a public or presigned URL for the given storage key.
        """
        ...


class ImageAnalysisPort(ABC):
    """
    Port for analyzing images using AI models to ensure they meet quality/content standards.
    """

    @abstractmethod
    async def validate_physique_image(self, file_data: bytes) -> tuple[bool, str]:
        """
        Check if the image contains a person with a bare torso/legs.
        Returns a tuple of (is_valid, reason).
        """
        ...


class EmailPort(ABC):
    """
    Port for sending emails (verification, notifications, etc.).
    """

    @abstractmethod
    async def send_verification_email(
        self, recipient_email: str, verification_token: str
    ) -> None:
        """
        Send a verification link to a user.
        """
        ...

    @abstractmethod
    async def send_claim_quiz_email(
        self, recipient_email: str, claim_token: str
    ) -> None:
        """
        Send a link to claim a pending quiz for an existing user.
        """
        ...

    @abstractmethod
    async def send_password_reset_email(
        self, recipient_email: str, reset_token: str
    ) -> None:
        """
        Send a password recovery link to a user.
        """
        ...
