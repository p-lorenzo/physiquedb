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
        Persist raw image bytes and return the public/signed URL.

        Args:
            file_data: Raw binary content of the uploaded image.
            filename: Desired object key / filename in the storage bucket.

        Returns:
            A URL string pointing to the stored image.

        Raises:
            StorageError: If the upload fails for any infrastructure reason.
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
