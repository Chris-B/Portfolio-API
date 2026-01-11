#!/usr/bin/env python3
"""
Test a sample RAG query for analyzing context retrieval quality.

Usage:
    python scripts/test_rag.py
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

from app.core.config import get_settings
from app.services.llm import LLMService
from app.services.rag import RAGService


async def test_query():
    settings = get_settings()
    llm = LLMService(settings)
    rag = RAGService(settings, llm)
    
    question = "What is Chris's background?"
    print(f"Question: {question}\n")
    
    context = await rag.get_context(question)
    print(f"\nContext retrieved:\n{context[:500]}..." if len(context) > 500 else f"\nContext retrieved:\n{context}")


if __name__ == "__main__":
    asyncio.run(test_query())
