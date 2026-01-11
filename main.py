#!/usr/bin/env python3
"""
Portfolio API - FastAPI backend for Q&A system with lip sync generation and mp4 video fetching.

This API provides endpoints for:
- Q&A system with lip sync generation and tts audio generation
- MP4 video fetching
- Health checks
"""

import logging
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.features.ask.router import router as ask_router
from app.features.health.router import router as health_router
from app.features.video.router import router as video_router
from app.features.documents.router import router as documents_router
from app.services.rag import init_rag_pool, close_rag_pool

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan handler for startup/shutdown events.

    This is where we initialize the RAG connection pool and close it on shutdown.
    """
    # Startup
    await init_rag_pool()
    yield
    # Shutdown
    await close_rag_pool()


settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    description="Backend API for portfolio - including Q&A system with lip sync generation and mp4 video fetching",
    version="0.1.0",
    lifespan=lifespan,
)

limiter = Limiter(key_func=get_remote_address, default_limits=["10/minute"])
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

""" CORS middleware """
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

""" Register routers with prefix """
app.include_router(health_router, prefix="/api")
app.include_router(ask_router, prefix="/api")
app.include_router(video_router, prefix="/api")
app.include_router(documents_router, prefix="/api")


@app.get("/")
async def root():
    """Root endpoint."""
    return {"message": "Portfolio API", "docs": "/docs"}
