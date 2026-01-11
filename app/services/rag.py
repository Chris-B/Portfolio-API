"""
RAG (Retrieval Augmented Generation) service for context retrieval.

This service is responsible for retrieving relevant context from a vector store
using pgvector and returning it to the LLM service for generation.
"""

import json
import logging
from typing import Optional

import asyncpg
from pgvector.asyncpg import register_vector

from app.core.config import Settings, get_settings
from app.services.llm import LLMService

logger = logging.getLogger(__name__)


# Global connection pool - initialized once at startup
_pool: Optional[asyncpg.Pool] = None


async def init_rag_pool():
    """Initializes the global RAG connection pool. Called at app startup."""
    global _pool
    if _pool is None:
        settings = get_settings()
        db_url = settings.database_url.replace("postgresql+asyncpg://", "postgresql://")
        
        async def init_connection(conn):
            await register_vector(conn)
        
        _pool = await asyncpg.create_pool(db_url, init=init_connection, min_size=2, max_size=10)
        logger.info("RAG connection pool initialized")
    return _pool


async def close_rag_pool():
    """Closes the global RAG connection pool. Called at app shutdown."""
    global _pool
    if _pool is not None:
        await _pool.close()
        _pool = None
        logger.info("RAG connection pool closed")


def get_rag_pool() -> Optional[asyncpg.Pool]:
    """Returns the global RAG connection pool."""
    return _pool


class RAGService:
    """Service for retrieving relevant context from vector store."""
    
    def __init__(self, settings: Settings, llm_service: LLMService):
        self.settings = settings
        self.llm_service = llm_service
    
    async def _get_pool(self):
        """Returns the global connection pool."""
        global _pool
        if _pool is None:
            await init_rag_pool()
        return _pool
    
    async def get_context(self, question: str, limit: int = 5) -> str:
        """
        Retrieves relevant context for the given question.
        
        1. Generates embedding for the question
        2. Queries pgvector for similar documents
        3. Returns concatenated relevant context
        """
        embedding = await self.llm_service.generate_embedding(question)
        
        pool = await self._get_pool()
        async with pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT content, 1 - (embedding <=> $1) as similarity
                FROM documents
                ORDER BY embedding <=> $1
                LIMIT $2
                """,
                embedding,
                limit
            )
        
        logger.debug(f"Found {len(rows)} documents for query")
        
        if not rows:
            return ""
        
        context_parts = [row["content"] for row in rows]
        return "\n\n".join(context_parts)
    
    async def add_document(self, content: str, metadata: Optional[dict] = None) -> int:
        """
        Adds a document to the vector store.
        
        Returns the document ID.
        """
        embedding = await self.llm_service.generate_embedding(content)
        metadata_json = json.dumps(metadata or {})
        
        pool = await self._get_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                INSERT INTO documents (content, metadata, embedding)
                VALUES ($1, $2::jsonb, $3)
                RETURNING id
                """,
                content,
                metadata_json,
                embedding
            )
            return row["id"]
