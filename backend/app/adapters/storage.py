"""
PhysiqueDB — Cloudflare R2 Storage Adapter

Concrete implementation of ImageStoragePort targeting Cloudflare R2
(S3-compatible object storage). In the MVP phase this is a stub that
returns a deterministic dummy URL. The real implementation will use
boto3 with R2 credentials.
"""

from __future__ import annotations

import logging
from typing import override

from app.domain.ports import ImageStoragePort

logger = logging.getLogger(__name__)

# ── Configuration (will move to env/settings in production) ─
_R2_PUBLIC_BASE = "https://r2.physiquedb.dev"


class CloudflareR2Adapter(ImageStoragePort):
    """
    Stub adapter for Cloudflare R2 object storage.

    TODO: Replace stub with real boto3 client initialisation:
        self._client = boto3.client(
            "s3",
            endpoint_url=settings.R2_ENDPOINT,
            aws_access_key_id=settings.R2_ACCESS_KEY,
            aws_secret_access_key=settings.R2_SECRET_KEY,
        )
    """

    @override
    async def save_image(self, file_data: bytes, filename: str) -> str:
        """
        Persist image bytes to R2 and return the public URL.

        Current behaviour (stub): logs the operation and returns a
        deterministic dummy URL without performing any network I/O.
        """
        size_kb = len(file_data) / 1024
        logger.info(
            "R2 STUB — would upload %.1f KB as '%s'",
            size_kb,
            filename,
        )

        # Stub: return a predictable URL for testing
        return f"{_R2_PUBLIC_BASE}/{filename}"
