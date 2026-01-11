"""
Pydantic schemas for the video feature.
"""

from pydantic import BaseModel, Field


class VideoStreamRequest(BaseModel):
    """Request body for streaming a video (used if POST is preferred)."""
    url: str = Field(..., description="URL to the remote video")