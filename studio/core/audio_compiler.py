"""
🎧 Audiobook Studio v3 - Audio Compiler
Compiles audio chunks into final audiobook with BGM/SFX
"""
import numpy as np
import soundfile as sf
from pathlib import Path
from typing import List, Optional, Callable
from pydub import AudioSegment

from studio.config import (
    SAMPLE_RATE,
    CROSSFADE_MS,
    SILENCE_BETWEEN_PARAGRAPHS_MS,
    AUDIO_FORMAT,
)


class AudioCompiler:
    """Compiles audio chunks into final audiobook"""
    
    def __init__(self):
        self.sample_rate = SAMPLE_RATE
        self.crossfade_ms = CROSSFADE_MS
        self.silence_ms = SILENCE_BETWEEN_PARAGRAPHS_MS
    
    def compile_chunks(
        self,
        chunk_paths: List[Path],
        output_path: Path,
        progress_callback: Optional[Callable] = None,
    ) -> Path:
        """
        Compile audio chunks into single file
        
        Args:
            chunk_paths: List of audio chunk file paths
            output_path: Path for output file
            progress_callback: Optional progress callback
            
        Returns:
            Path to compiled audio file
        """
        if not chunk_paths:
            raise ValueError("No chunks to compile")
        
        if progress_callback:
            progress_callback("Starting audio compilation...")
        
        # Load first chunk
        combined = AudioSegment.from_file(str(chunk_paths[0]))
        
        total = len(chunk_paths)
        for i, chunk_path in enumerate(chunk_paths[1:], start=2):
            if progress_callback:
                progress_callback(f"Merging chunk {i}/{total}")
            
            # Load chunk
            chunk = AudioSegment.from_file(str(chunk_path))
            
            # Add with crossfade
            combined = combined.append(chunk, crossfade=self.crossfade_ms)
        
        # Export
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Determine format from extension
        format_map = {
            ".mp3": "mp3",
            ".wav": "wav",
            ".flac": "flac",
            ".ogg": "ogg",
        }
        output_format = format_map.get(output_path.suffix.lower(), "mp3")
        
        if progress_callback:
            progress_callback(f"Exporting to {output_format}...")
        
        combined.export(str(output_path), format=output_format)
        
        if progress_callback:
            progress_callback(f"Compiled: {output_path}")
        
        return output_path
    
    def add_silence(self, audio: AudioSegment, duration_ms: int) -> AudioSegment:
        """Add silence to end of audio"""
        silence = AudioSegment.silent(duration=duration_ms)
        return audio + silence
    
    def create_pause(self, duration_seconds: float) -> AudioSegment:
        """Create a silence segment"""
        return AudioSegment.silent(duration=int(duration_seconds * 1000))
    
    def mix_bgm(
        self,
        speech: AudioSegment,
        bgm: AudioSegment,
        bgm_volume: float = 0.3,
        fade_in_ms: int = 2000,
        fade_out_ms: int = 2000,
    ) -> AudioSegment:
        """
        Mix background music underneath speech
        
        Args:
            speech: Main speech audio
            bgm: Background music
            bgm_volume: Volume level (0-1, relative to speech)
            fade_in_ms: Fade in duration
            fade_out_ms: Fade out duration
        """
        # Adjust BGM volume
        bgm = bgm - (30 * (1 - bgm_volume))  # dB reduction
        
        # Loop BGM if needed
        if len(bgm) < len(speech):
            repeats = (len(speech) // len(bgm)) + 1
            bgm = bgm * repeats
        
        # Trim to speech length
        bgm = bgm[:len(speech)]
        
        # Apply fades
        bgm = bgm.fade_in(fade_in_ms).fade_out(fade_out_ms)
        
        # Mix
        return speech.overlay(bgm)
    
    def insert_sfx(
        self,
        audio: AudioSegment,
        sfx: AudioSegment,
        position_ms: int,
        volume: float = 1.0,
    ) -> AudioSegment:
        """
        Insert sound effect at specific position
        
        Args:
            audio: Main audio
            sfx: Sound effect to insert
            position_ms: Position in milliseconds
            volume: Volume level (0-1)
        """
        # Adjust volume
        if volume != 1.0:
            sfx = sfx - (20 * (1 - volume))
        
        # Overlay at position
        return audio.overlay(sfx, position=position_ms)
    
    def normalize_audio(
        self,
        audio: AudioSegment,
        target_dbfs: float = -20.0
    ) -> AudioSegment:
        """Normalize audio to target volume"""
        change = target_dbfs - audio.dBFS
        return audio.apply_gain(change)
    
    def compile_with_markers(
        self,
        chunks: List[dict],
        output_path: Path,
        assets_dir: Path,
        progress_callback: Optional[Callable] = None,
    ) -> Path:
        """
        Compile chunks with SFX/BGM/pause markers
        
        Args:
            chunks: List of chunk dicts with type, path, etc.
            output_path: Output file path
            assets_dir: Directory containing assets
            progress_callback: Progress callback
        """
        combined = AudioSegment.empty()
        current_bgm: Optional[AudioSegment] = None
        
        total = len(chunks)
        for i, chunk in enumerate(chunks):
            if progress_callback:
                progress_callback(f"Processing {i+1}/{total}")
            
            chunk_type = chunk.get("type", "speech")
            
            if chunk_type == "speech":
                # Load speech audio
                audio_path = chunk.get("audio_path")
                if audio_path and Path(audio_path).exists():
                    speech = AudioSegment.from_file(str(audio_path))
                    
                    # Mix with BGM if active
                    if current_bgm:
                        speech = self.mix_bgm(speech, current_bgm, bgm_volume=0.3)
                    
                    combined += speech
            
            elif chunk_type == "pause":
                duration = chunk.get("duration", 1.0)
                combined += self.create_pause(duration)
            
            elif chunk_type == "sfx":
                asset_id = chunk.get("asset_id")
                volume = chunk.get("volume", 1.0)
                sfx_path = assets_dir / "sfx" / f"{asset_id}.mp3"
                
                if sfx_path.exists():
                    sfx = AudioSegment.from_file(str(sfx_path))
                    # Insert at current position
                    position = len(combined)
                    combined = self.insert_sfx(combined, sfx, position, volume)
            
            elif chunk_type == "bgm":
                asset_id = chunk.get("asset_id")
                if asset_id == "stop":
                    current_bgm = None
                else:
                    bgm_path = assets_dir / "bgm" / f"{asset_id}.mp3"
                    if bgm_path.exists():
                        current_bgm = AudioSegment.from_file(str(bgm_path))
        
        # Normalize final audio
        combined = self.normalize_audio(combined)
        
        # Export
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_format = output_path.suffix[1:] or "mp3"
        combined.export(str(output_path), format=output_format)
        
        if progress_callback:
            progress_callback(f"Final output: {output_path}")
        
        return output_path
