"""
Health check endpoint.

API Endpoints:
    GET /api/health
"""

from fastapi import APIRouter

router = APIRouter(prefix="/health", tags=["health"])


@router.get("")
async def health_check() -> dict:
    """Check if the API is running."""
    return {"status": "healthy"}
