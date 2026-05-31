"""
OceanWatch — Media Service

Handles file uploads with local and S3-compatible storage.
"""

import logging
import os
import uuid
from pathlib import Path
from typing import Optional, Tuple

from fastapi import UploadFile

from app.config.settings import get_settings

settings = get_settings()
logger = logging.getLogger("oceanwatch.media")


class MediaService:
    """
    Handles media uploads with support for local filesystem
    and AWS S3 (production). Includes basic metadata extraction.
    """

    def __init__(self):
        self.storage_backend = settings.MEDIA_STORAGE_BACKEND
        self.local_dir = Path(settings.LOCAL_MEDIA_DIR)
        self.local_dir.mkdir(parents=True, exist_ok=True)

    async def upload_file(
        self, file: UploadFile, subfolder: str = "reports"
    ) -> dict:
        """Upload a file and return metadata."""
        file_ext = os.path.splitext(file.filename or "file")[1].lower()
        file_id = str(uuid.uuid4())
        filename = f"{file_id}{file_ext}"

        # Determine media type
        media_type = "image"
        if file_ext in (".mp4", ".mov", ".avi", ".webm"):
            media_type = "video"

        if self.storage_backend == "local":
            url = await self._save_local(file, subfolder, filename)
        else:
            url = await self._save_s3(file, subfolder, filename)

        # Read file size
        file.file.seek(0, 2)
        file_size = file.file.tell()
        file.file.seek(0)

        return {
            "url": url,
            "type": media_type,
            "filename": filename,
            "original_filename": file.filename,
            "file_size_bytes": file_size,
            "mime_type": file.content_type,
            "thumbnail_url": None,  # Generate in production
        }

    async def _save_local(
        self, file: UploadFile, subfolder: str, filename: str
    ) -> str:
        """Save file to local filesystem."""
        folder = self.local_dir / subfolder
        folder.mkdir(parents=True, exist_ok=True)
        filepath = folder / filename

        content = await file.read()
        with open(filepath, "wb") as f:
            f.write(content)

        url = f"/media/{subfolder}/{filename}"
        logger.info(f"File saved locally: {filepath}")
        return url

    async def _save_s3(
        self, file: UploadFile, subfolder: str, filename: str
    ) -> str:
        """
        Upload to S3. Placeholder — use boto3 in production.
        """
        s3_key = f"{subfolder}/{filename}"
        s3_url = f"https://{settings.AWS_S3_BUCKET}.s3.{settings.AWS_S3_REGION}.amazonaws.com/{s3_key}"
        logger.info(f"[S3 MOCK] Would upload to: {s3_url}")
        # In production: use aioboto3 for async S3 upload
        return s3_url


media_service = MediaService()
