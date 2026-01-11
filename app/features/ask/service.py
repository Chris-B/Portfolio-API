"""
Business logic for the ask feature.

This module provides the service pipeline for handling Q&A requests.
"""

import asyncio
import logging
import time
from pathlib import Path

from app.core.config import Settings
from app.features.ask.schemas import AskResponse, LipSyncData, MouthCue
from app.services.llm import LLMService
from app.services.tts import TTSService
from app.services.lipsync import LipSyncService
from app.services.rag import RAGService
from app.services.s3 import S3Service

logger = logging.getLogger(__name__)

class AskService:
    """Service for handling Q&A requests."""
    
    def __init__(self, settings: Settings):
        """
        Initialize the AskService with the provided settings.

        Args:
            settings (Settings): The application settings.
        """
        self.settings = settings
        self.llm_service = LLMService(settings)
        self.tts_service = TTSService(settings)
        self.s3_service = S3Service(settings)
        self.lipsync_service = LipSyncService(settings)
        self.rag_service = RAGService(settings, self.llm_service)
    
    async def process_question(self, question: str) -> AskResponse:
        """
        Process a user question through the full pipeline:

        Args: 
            question (str): The user's question to process.

        Returns:
            AskResponse: The response object containing the response text, audio URL, and lip sync data.
        
        Pipeline:
        1. Query RAG for relevant context
        2. Generate response with LLM
        3. Generate audio with ElevenLabs
        4. Upload audio to S3
        5. Generate lip sync data with Rhubarb (Runs in parallel with S3 upload)
        6. Return combined response
        """
        total_start = time.perf_counter()
        timings = {}
        
        # Step 1: Get relevant context from RAG
        start = time.perf_counter()
        context = await self.rag_service.get_context(question)
        timings["rag"] = time.perf_counter() - start
        
        # Step 2: Generate response text with LLM
        start = time.perf_counter()
        response_text = await self.llm_service.generate_response(question, context)
        timings["llm"] = time.perf_counter() - start
        
        # Step 3: Generate audio from text
        start = time.perf_counter()
        audio_path = await self.tts_service.generate_audio(response_text)
        timings["tts"] = time.perf_counter() - start
        
        # Step 4 & 5: Run lipsync and S3 upload in parallel
        start = time.perf_counter()
        
        async def run_lipsync():
            return await self.lipsync_service.generate_lipsync(audio_path)
        
        async def run_s3_upload():
            loop = asyncio.get_event_loop()
            s3_file_name = await loop.run_in_executor(
                None, self.s3_service.upload_audio_to_s3, audio_path
            )
            return s3_file_name
        
        lip_sync_data, s3_file_name = await asyncio.gather(
            run_lipsync(),
            run_s3_upload()
        )
        
        s3_audio_url = self.s3_service.generate_presigned_url(s3_file_name)
        timings["lipsync+s3"] = time.perf_counter() - start
        
        # Step 6: Cleanup temporary files
        self._cleanup_temp_files(audio_path)
        
        timings["total"] = time.perf_counter() - total_start
        
        # Log timing summary
        logger.info(
            f"Timing: RAG={timings['rag']:.2f}s, LLM={timings['llm']:.2f}s, "
            f"TTS={timings['tts']:.2f}s, Lipsync+S3={timings['lipsync+s3']:.2f}s, "
            f"Total={timings['total']:.2f}s"
        )
        
        return AskResponse(
            text=response_text,
            audio_url=s3_audio_url,
            lip_sync_data=lip_sync_data
        )
    
    def _cleanup_temp_files(self, audio_path: str) -> None:
        """
        Remove temporary WAV and JSON files from local storage after processing.
        
        Args:
            audio_path (str): Path to the audio file.
        """
        try:
            audio_file = Path(audio_path)
            json_file = audio_file.with_suffix(".json")
            
            if audio_file.exists():
                audio_file.unlink()
            if json_file.exists():
                json_file.unlink()
        except Exception as e:
            logger.warning(f"Cleanup failed: {e}")
