"""
S3 service for audio storage. Uses boto3 for aws interactions.
"""

import logging
import uuid
from pathlib import Path

import boto3
from botocore.exceptions import ClientError

from app.core.config import Settings

logger = logging.getLogger(__name__)

class S3Service:
    """Service for audio storage using S3."""
    
    def __init__(self, settings: Settings):
        """
        Initializes the S3 service and boto3 client.

        Args:
            settings: The application settings.
        """
        self.settings = settings
        self.client = boto3.Session(
            aws_access_key_id=settings.storage_access_key,
            aws_secret_access_key=settings.storage_secret_key,
            region_name=settings.storage_region
        ).client("s3")
        self.bucket_name = settings.storage_bucket
    
    def generate_presigned_url(self, s3_file_name: str) -> str:
        """
        Generates a presigned url for the uploaded audio file. TTL - 1 hour.

        Args:
            s3_file_name: The name of the file in S3.

        Returns:
            The presigned url.
        """
        signed_url = self.client.generate_presigned_url(
            "get_object",
            Params={"Bucket": self.bucket_name, "Key": s3_file_name},
            ExpiresIn=3600,
        )
        return signed_url
    
    def upload_audio_to_s3(self, audio_file: str) -> str:
        """
        Uploads the audio file (.wav) to the s3 bucket.

        Args:
            audio_file: The path to the audio file.

        Returns:
            The name of the file in S3.
        """
        ext = Path(audio_file).suffix or ".wav"
        s3_file_name = f"{uuid.uuid4()}{ext}"

        try:
            self.client.upload_file(audio_file, self.bucket_name, s3_file_name)
        except ClientError as e:
            logger.error(f"S3 upload failed: {e}")
            raise RuntimeError(f"Failed to upload audio to S3: {e}")

        logger.debug(f"Uploaded {s3_file_name} to S3")
        return s3_file_name
