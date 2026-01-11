"""
Text-to-Speech service using ElevenLabs SDK.
"""

import asyncio
import logging
import uuid
import wave
from pathlib import Path

from elevenlabs import ElevenLabs

from app.core.config import Settings

logger = logging.getLogger(__name__)


class TTSService:
    """Service for generating audio from text using ElevenLabs."""
    
    SAMPLE_RATE = 22050
    CHANNELS = 1
    SAMPLE_WIDTH = 2
    
    def __init__(self, settings: Settings):
        """
        Initializes the TTS service and ElevenLabs client.

        Args:
            settings: The application settings.
        """
        self.settings = settings
        self.client = ElevenLabs(api_key=settings.elevenlabs_api_key)
        self.voice_id = settings.elevenlabs_voice_id
        self.output_dir = Path("temp")
        self.output_dir.mkdir(exist_ok=True)
    
    async def generate_audio(self, text: str) -> str:
        """
        Generate audio from text using ElevenLabs API.

        Args:
            text: The text (str) to convert to audio.

        Returns:
            The path (str) to the generated audio file (WAV format for Rhubarb).
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._generate_audio_sync, text)
    
    def _generate_audio_sync(self, text: str) -> str:
        """Synchronous TTS generation (runs in thread pool)."""
        audio = self.client.text_to_speech.convert(
            voice_id=self.voice_id,
            text=text,
            model_id="eleven_flash_v2_5",
            output_format="pcm_22050",
            voice_settings={
                "stability": 0.5,
                "similarity_boost": 0.75
            }
        )
        
        pcm_data = b"".join(chunk for chunk in audio)
        
        filename = f"{uuid.uuid4()}.wav"
        filepath = self.output_dir / filename
        
        with wave.open(str(filepath), "wb") as wav_file:
            wav_file.setnchannels(self.CHANNELS)
            wav_file.setsampwidth(self.SAMPLE_WIDTH)
            wav_file.setframerate(self.SAMPLE_RATE)
            wav_file.writeframes(pcm_data)
        
        logger.debug(f"Generated audio: {filepath}")
        return str(filepath)
