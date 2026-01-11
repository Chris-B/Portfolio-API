#!/usr/bin/env python3
"""
RAG - Clear documents from database.

Usage:
    python scripts/clear_rag.py
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

import asyncpg
from app.core.config import get_settings


async def clear_documents():
    settings = get_settings()
    db_url = settings.database_url.replace("postgresql+asyncpg://", "postgresql://")
    
    conn = await asyncpg.connect(db_url)
    await conn.execute("TRUNCATE documents RESTART IDENTITY")
    await conn.close()
    print("Cleared all documents")


if __name__ == "__main__":
    asyncio.run(clear_documents())
