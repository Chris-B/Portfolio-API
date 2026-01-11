#!/usr/bin/env python3
"""
Debug RAG storage and retrieval.

Usage:
    python scripts/debug_rag.py
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

import asyncpg
from pgvector.asyncpg import register_vector
from app.core.config import get_settings
from app.services.llm import LLMService

async def debug():
    """
    Debug RAG storage and retrieval.

    1. Check document count in database
    2. Fetch a sample embedding from database
    3. Generate a sample embedding using LLM
    4. Perform a sample query using the embeddings
    """
    settings = get_settings()
    db_url = settings.database_url.replace("postgresql+asyncpg://", "postgresql://")
    
    conn = await asyncpg.connect(db_url)
    await register_vector(conn)
    
    count = await conn.fetchval("SELECT COUNT(*) FROM documents")
    print(f"Total documents: {count}")
    
    row = await conn.fetchrow("SELECT id, LEFT(content, 50) as content, embedding FROM documents LIMIT 1")
    if row:
        print(f"\nDoc {row['id']}: {row['content']}...")
        print(f"Embedding type: {type(row['embedding'])}")
        emb = row['embedding']
        if emb is not None and len(emb) > 0:
            print(f"Embedding length: {len(emb)}")
            print(f"First 3 values: {emb[:3]}")
    
    llm = LLMService(settings)
    question = "What is Chris's background?"
    embedding = await llm.generate_embedding(question)
    
    print(f"\nQuery embedding type: {type(embedding)}")
    print(f"Query embedding length: {len(embedding)}")
    
    # Try the query
    try:
        rows = await conn.fetch(
            """
            SELECT id, LEFT(content, 100) as content, 1 - (embedding <=> $1) as similarity
            FROM documents
            ORDER BY embedding <=> $1
            LIMIT 3
            """,
            embedding
        )
        print(f"\nQuery returned {len(rows)} rows")
        for row in rows:
            print(f"  ID {row['id']}: similarity={row['similarity']:.4f}")
            print(f"    {row['content']}...")
    except Exception as e:
        print(f"\nQuery error: {type(e).__name__}: {e}")
    
    await conn.close()


if __name__ == "__main__":
    asyncio.run(debug())
