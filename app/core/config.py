"""
Application configuration using Pydantic Settings.

This module provides a Settings class that loads configuration from environment variables.
See .env.example for environment variable configuration.
"""

from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # App
    app_name: str = "Portfolio API"
    debug: bool = False
    
    # CORS with localhost fallback
    cors_origins: list[str] = ["http://localhost:3000"]
    
    # OpenAI
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    
    # ElevenLabs TTS
    elevenlabs_api_key: str = ""
    elevenlabs_voice_id: str = ""
    
    # Database (pgvector for RAG)
    database_url: str = ""
    
    # Storage (AWS S3 bucket for audio files)
    storage_bucket: str = ""
    storage_access_key: str = ""
    storage_secret_key: str = ""
    storage_region: str = ""
    
    # Lip Sync (Rhubarb)
    rhubarb_fallback_path: str = ""
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
