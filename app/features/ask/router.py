"""
Router for the ask feature.

This module provides a router for the ask feature.
API Endpoints: 
    POST /api/ask
"""

from fastapi import APIRouter, HTTPException

from app.core.dependencies import SettingsDep
from app.features.ask.schemas import AskRequest, AskResponse
from app.features.ask.service import AskService

router = APIRouter(prefix="/ask", tags=["ask"])

@router.post("", response_model=AskResponse)
async def ask_question(request: AskRequest, settings: SettingsDep) -> AskResponse:
    """
    Ask the avatar a question.
    
    Returns the generated response text, audio URL, and lip sync data in JSON format.
    
    Throws an HTTPException with status code 500 if an error occurs.
    """
    try:
        service = AskService(settings)
        return await service.process_question(request.question)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
