"""
PhysiqueDB — Cloudflare R2 Storage Adapter

Concrete implementation of ImageStoragePort targeting Cloudflare R2
(S3-compatible object storage).
"""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import TYPE_CHECKING, override

from boto3 import client  # type: ignore[reportUnknownMemberType]
from botocore.config import Config

from app.domain.ports import ImageStoragePort

if TYPE_CHECKING:
    from mypy_boto3_s3 import S3Client

logger = logging.getLogger(__name__)

# ── Configuration (Loaded from environment variables) ─────────
R2_ACCOUNT_ID = os.getenv("R2_ACCOUNT_ID")
R2_ACCESS_KEY = os.getenv("R2_ACCESS_KEY")
R2_SECRET_KEY = os.getenv("R2_SECRET_KEY")
R2_BUCKET_NAME = os.getenv("R2_BUCKET_NAME", "physiquedb-images")
R2_PUBLIC_DOMAIN = os.getenv(
    "R2_PUBLIC_DOMAIN"
)  # e.g., pub-abc.r2.dev or custom domain


class CloudflareR2Adapter(ImageStoragePort):
    """
    Adapter for Cloudflare R2 object storage using boto3.
    """

    _endpoint_url: str
    _s3_client: S3Client

    def __init__(self):
        if not all([R2_ACCOUNT_ID, R2_ACCESS_KEY, R2_SECRET_KEY]):
            logger.warning(
                "R2 credentials missing. Storage operations will fail. "
                + "Ensure R2_ACCOUNT_ID, R2_ACCESS_KEY, and R2_SECRET_KEY are set."
            )

        self._endpoint_url = f"https://{R2_ACCOUNT_ID}.r2.cloudflarestorage.com"
        self._s3_client = client(
            "s3",
            endpoint_url=self._endpoint_url,
            aws_access_key_id=R2_ACCESS_KEY,
            aws_secret_access_key=R2_SECRET_KEY,
            config=Config(signature_version="s3v4"),
            region_name="auto",  # R2 expects "auto"
        )

    @override
    async def save_image(self, file_data: bytes, filename: str) -> str:
        """
        Persist image bytes to R2 and return the public URL.
        """
        try:
            # Note: upload_fileobj or put_object are synchronous in boto3.
            # In a high-traffic production app, we'd use aiobotocore for true async.
            # For MVP/Staging, this is acceptable within FastAPI's thread pool.
            _ = self._s3_client.put_object(
                Bucket=R2_BUCKET_NAME,
                Key=filename,
                Body=file_data,
                ContentType="image/jpeg",  # Defaulting to jpeg, can be improved to detect MIME
            )

            logger.info(
                "Successfully uploaded '%s' to R2 bucket '%s'", filename, R2_BUCKET_NAME
            )

            return filename

        except Exception as e:
            logger.error("Failed to upload image to R2: %s", str(e))
            raise

    @override
    async def get_image_url(self, storage_key: str) -> str:
        # If the key is already a full URL (like the mock ones from placehold.co)
        if storage_key.startswith("http://") or storage_key.startswith("https://"):
            return storage_key
            
        try:
            # Generate a presigned URL valid for 1 hour (3600 seconds)
            url = self._s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': R2_BUCKET_NAME, 'Key': storage_key},
                ExpiresIn=3600
            )
            return url
        except Exception as e:
            logger.error("Failed to generate presigned URL for %s: %s", storage_key, str(e))
            # Fallback to direct public URL if presigned fails
            if R2_PUBLIC_DOMAIN:
                domain = R2_PUBLIC_DOMAIN.replace("https://", "").replace("http://", "").rstrip("/")
                return f"https://{domain}/{storage_key}"
            return f"{self._endpoint_url}/{R2_BUCKET_NAME}/{storage_key}"


class LocalStorageAdapter(ImageStoragePort):
    """
    Adapter for storing images locally during development.
    """

    def __init__(self, upload_dir: str = "uploads"):
        self.upload_dir = Path(upload_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    @override
    async def save_image(self, file_data: bytes, filename: str) -> str:
        file_path = self.upload_dir / filename
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_bytes(file_data)
        
        logger.info("Successfully saved '%s' to local storage", filename)
        
        return filename

    @override
    async def get_image_url(self, storage_key: str) -> str:
        if storage_key.startswith("http://") or storage_key.startswith("https://"):
            return storage_key
            
        # This assumes the backend mounts the /uploads directory statically
        return f"http://localhost:8000/uploads/{storage_key}"

def get_storage_adapter() -> ImageStoragePort:
    if os.getenv("ENVIRONMENT") == "local":
        return LocalStorageAdapter()
    return CloudflareR2Adapter()

