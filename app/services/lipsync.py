"""
Lip sync service using Rhubarb Lip Sync.

This service is used to generate lip sync data from audio files using Rhubarb Lip Sync.
"""

import asyncio
import json
import logging
import shutil
import subprocess
from pathlib import Path

from app.core.config import Settings
from app.features.ask.schemas import LipSyncData, MouthCue

logger = logging.getLogger(__name__)


class LipSyncService:
    """Service for generating lip sync data from audio using Rhubarb."""
    
    def __init__(self, settings: Settings):
        self.settings = settings
    
    async def generate_lipsync(self, audio_path: str) -> LipSyncData:
        """
        Generate lip sync data from audio file using Rhubarb Lip Sync.

        Args:
            audio_path (str): Path to audio file.

        Returns:
            LipSyncData: Lip sync data.
        
        Rhubarb outputs JSON in format:
        {
            "mouthCues": [
                {"start": 0.00, "end": 0.05, "value": "X"},
                {"start": 0.05, "end": 0.27, "value": "D"},
                ...
            ]
        }
        
        Viseme mapping (used by frontend):
        A → viseme_PP, B → viseme_kk, C → viseme_I, D → viseme_aa,
        E → viseme_O, F → viseme_U, G → viseme_FF, H → viseme_TH, X → viseme_PP
        """
        output_path = Path(audio_path).with_suffix(".json")
        
        # Run Rhubarb in a thread pool to avoid blocking
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            self._run_rhubarb,
            audio_path,
            str(output_path)
        )
        
        # Parse the output
        with open(output_path, "r") as f:
            data = json.load(f)
        
        mouth_cues = [
            MouthCue(start=cue["start"], end=cue["end"], value=cue["value"])
            for cue in data.get("mouthCues", [])
        ]
        
        return LipSyncData(mouthCues=mouth_cues)
    
    def _run_rhubarb(self, audio_path: str, output_path: str) -> None:
        """
        Run Rhubarb Lip Sync CLI tool.

        Args:
            audio_path (str): Path to audio file.
            output_path (str): Path to output file.
        """
        rhubarb_path = shutil.which("rhubarb")
        if not rhubarb_path:
            # Fallback to common install location on Windows
            rhubarb_path = self.settings.rhubarb_fallback_path
        
        logger.debug(f"Using rhubarb at: {rhubarb_path}")
        
        cmd = [
            rhubarb_path,
            "-f", "json",  # Output format
            "-o", output_path,  # Output file
            "-r", "phonetic",  # Use faster phonetic recognizer (vs pocketSphinx)
            "--machineReadable",  # Suppress progress output
            audio_path  # Input audio
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        
        if result.returncode != 0:
            raise RuntimeError(f"Rhubarb failed: {result.stderr}")
