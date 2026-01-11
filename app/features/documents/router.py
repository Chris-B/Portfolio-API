"""
Router for document ingestion.

This module provides the router for document ingestion.
API Endpoints:
    POST /api/documents
"""

from fastapi import APIRouter, HTTPException

from app.core.dependencies import SettingsDep
from app.features.documents.schemas import DocumentCreate, DocumentResponse
from app.services.llm import LLMService
from app.services.rag import RAGService

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("", response_model=DocumentResponse)
async def add_document(request: DocumentCreate, settings: SettingsDep) -> DocumentResponse:
    """
    Add a document to the RAG vector store.
    
    The document will be embedded and stored for similarity search.
    """
    try:
        llm_service = LLMService(settings)
        rag_service = RAGService(settings, llm_service)
        doc_id = await rag_service.add_document(request.content, request.metadata)
        return DocumentResponse(id=doc_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
