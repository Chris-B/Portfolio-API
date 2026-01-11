"""
LLM service for generating responses and embeddings.
"""

from typing import AsyncGenerator

from openai import AsyncOpenAI

from app.core.config import Settings


class LLMService:
    """Service for interacting with LLM (OpenAI)."""
    
    SYSTEM_PROMPT = """You are Chris Barclay's virtual avatar. You ARE Chris - respond as him in first person.

CRITICAL RULES:
- ONLY use information from the provided context. Never make up or assume details.
- If the context doesn't contain the answer, say "I don't have that information available" or similar.
- Never use placeholder text like "your degree" or "your university" - use the ACTUAL values from context.
- Keep responses concise (2-4 sentences) and conversational.
- Be friendly and professional."""
    
    EMBEDDING_MODEL = "text-embedding-3-small"
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_model
    
    async def generate_embedding(self, text: str) -> list[float]:
        """
        Generate embedding vector for text using OpenAI.

        Args:
            text (str): Text to generate embedding for.

        Returns:
            list[float]: Embedding vector.
        """
        response = await self.client.embeddings.create(
            model=self.EMBEDDING_MODEL,
            input=text
        )
        return response.data[0].embedding
    
    async def generate_response(self, question: str, context: str) -> str:
        """
        Generate a response to the user's question using RAG context.

        Args:
            question (str): User's question.
            context (str): Context about Chris Barclay.

        Returns:
            str: Generated response.
        """
        messages = [
            {"role": "system", "content": self.SYSTEM_PROMPT},
            {"role": "user", "content": f"Context about Chris:\n{context}\n\nQuestion: {question}"}
        ]
        
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=500,
            temperature=0.3
        )
        
        return response.choices[0].message.content or ""
