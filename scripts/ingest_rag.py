#!/usr/bin/env python3
"""
Bulk document ingestion script for RAG.

Usage:
    python scripts/ingest_documents.py

Documents are located in the `data/` folder as markdown or text files.
Each file will be chunked and ingested into the vector store.
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

from app.core.config import get_settings
from app.services.llm import LLMService
from app.services.rag import RAGService


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> list[str]:
    """
    Split text into overlapping chunks for better retrieval.
    
    Args:
        text: The text to chunk
        chunk_size: Target size of each chunk in characters
        overlap: Number of characters to overlap between chunks
    """
    chunks = []
    
    # Split by paragraphs first
    paragraphs = text.split("\n\n")
    
    current_chunk = ""
    for para in paragraphs:
        para = para.strip()
        if not para:
            continue
            
        # If adding this paragraph exceeds chunk size, save current and start new
        if len(current_chunk) + len(para) > chunk_size and current_chunk:
            chunks.append(current_chunk.strip())
            # Keep overlap from end of previous chunk
            current_chunk = current_chunk[-overlap:] if len(current_chunk) > overlap else current_chunk
        
        current_chunk += "\n\n" + para if current_chunk else para
    
    # Don't forget the last chunk
    if current_chunk.strip():
        chunks.append(current_chunk.strip())
    
    return chunks


def parse_markdown_file(filepath: Path) -> list[dict]:
    """
    Parse a markdown file into documents with metadata.

    Args:
        filepath: Path to the markdown file
    
    Supports frontmatter-style metadata:
    ---
    category: work_experience
    ---
    Content here...
    """
    content = filepath.read_text(encoding="utf-8")
    
    metadata = {"source": filepath.name}
    
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            frontmatter = parts[1].strip()
            content = parts[2].strip()
            
            for line in frontmatter.split("\n"):
                if ":" in line:
                    key, value = line.split(":", 1)
                    metadata[key.strip()] = value.strip()
    
    chunks = chunk_text(content)
    
    return [{"content": chunk, "metadata": metadata} for chunk in chunks]


async def ingest_all_documents(data_dir: Path):
    """
    Ingest all documents from the data directory into the vector store.

    Args:
        data_dir: Path to the data directory
    """
    settings = get_settings()
    llm_service = LLMService(settings)
    rag_service = RAGService(settings, llm_service)
    
    files = list(data_dir.glob("**/*.md")) + list(data_dir.glob("**/*.txt"))
    
    if not files:
        print(f"No .md or .txt files found in {data_dir}")
        print("Create some files and try again!")
        return
    
    print(f"Found {len(files)} files to ingest")
    
    total_chunks = 0
    for filepath in files:
        print(f"\nProcessing: {filepath.name}")
        
        documents = parse_markdown_file(filepath)
        print(f"  → {len(documents)} chunks")
        
        for doc in documents:
            try:
                doc_id = await rag_service.add_document(doc["content"], doc["metadata"])
                print(f"    ✓ Added chunk (id: {doc_id})")
                total_chunks += 1
            except Exception as e:
                print(f"    ✗ Error: {e}")
    
    print(f"\n{'='*50}")
    print(f"Done! Ingested {total_chunks} chunks from {len(files)} files")


if __name__ == "__main__":
    data_dir = Path(__file__).parent.parent / "data"
    
    if not data_dir.exists():
        print(f"Creating data directory: {data_dir}")
        data_dir.mkdir(parents=True)
        print("Add your .md or .txt files to this folder and run again!")
    else:
        asyncio.run(ingest_all_documents(data_dir))
