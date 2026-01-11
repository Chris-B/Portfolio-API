"""
Pydantic schemas for the documents feature.
"""

from pydantic import BaseModel, Field


class DocumentCreate(BaseModel):
    """Request body for adding a document."""
    content: str = Field(..., min_length=1, description="Document content to embed")
    metadata: dict | None = Field(default=None, description="Optional metadata")


class DocumentResponse(BaseModel):
    """Response after adding a document."""
    id: int = Field(..., description="Document ID")
    message: str = Field(default="Document added successfully")
