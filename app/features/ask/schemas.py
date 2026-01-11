"""
Pydantic schemas for the ask feature.
Input: AskRequest
Output: AskResponse
Description: Schemas for the input and output of the ask feature, 
a service that allows the frontend to prompt a first-person response about Chris Barclay.
"""

from pydantic import BaseModel, Field, field_validator


class MouthCue(BaseModel):
    """Single mouth cue for lip sync animation."""
    start: float = Field(..., description="Start time in seconds")
    end: float = Field(..., description="End time in seconds")
    value: str = Field(..., description="Viseme letter (A-H, X)")


class LipSyncData(BaseModel):
    """Lip sync data matching Rhubarb output format."""
    mouthCues: list[MouthCue]


class AskRequest(BaseModel):
    """Request body for asking a question."""
    question: str = Field(..., min_length=3, max_length=500, description="User's question")

    @field_validator("question")
    @classmethod
    def validate_question(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("question must not be empty")
        return v


class AskResponse(BaseModel):
    """Response containing audio URL, lip sync data, and text."""
    text: str = Field(..., description="Generated response text")
    audio_url: str = Field(..., description="URL to the generated audio file")
    lip_sync_data: LipSyncData = Field(..., description="Lip sync timing data")
