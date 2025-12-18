"""
🎧 Audiobook Studio v3 - Voice Manager
Manages voices, samples, and voice registry
"""
import json
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict

from studio.config import (
    AUDIO_SAMPLES_DIR,
    TRAINED_VOICES_DIR,
    DOWNLOADED_VOICES_DIR,
    VOICES_DIR,
)


@dataclass
class VoiceInfo:
    """Information about a voice"""
    name: str
    voice_type: str  # "audio_sample", "trained", "downloaded"
    path: Path
    audio_file: Path
    language: str = "hi"
    description: str = ""
    
    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "voice_type": self.voice_type,
            "path": str(self.path),
            "audio_file": str(self.audio_file),
            "language": self.language,
            "description": self.description,
        }


class VoiceManager:
    """Manages voice samples and configurations"""
    
    def __init__(self):
        self.registry_path = VOICES_DIR / "voice_registry.json"
        self.voices: Dict[str, VoiceInfo] = {}
        self._scan_voices()
    
    def _scan_voices(self):
        """Scan all voice directories and build registry"""
        self.voices.clear()
        
        # Scan audio samples (for voice cloning)
        self._scan_directory(AUDIO_SAMPLES_DIR, "audio_sample")
        
        # Scan trained voices
        self._scan_directory(TRAINED_VOICES_DIR, "trained")
        
        # Scan downloaded voices
        self._scan_directory(DOWNLOADED_VOICES_DIR, "downloaded")
        
        # Save registry
        self._save_registry()
    
    def _scan_directory(self, directory: Path, voice_type: str):
        """Scan a directory for voice folders"""
        if not directory.exists():
            return
        
        for item in directory.iterdir():
            if item.is_dir():
                # Look for audio files
                audio_files = (
                    list(item.glob("*.mp3")) + 
                    list(item.glob("*.wav")) + 
                    list(item.glob("*.flac"))
                )
                
                if audio_files:
                    voice = VoiceInfo(
                        name=item.name,
                        voice_type=voice_type,
                        path=item,
                        audio_file=audio_files[0],
                    )
                    
                    # Check for config.json with additional info
                    config_file = item / "config.json"
                    if config_file.exists():
                        try:
                            with open(config_file, 'r', encoding='utf-8') as f:
                                config = json.load(f)
                                voice.language = config.get("language", "hi")
                                voice.description = config.get("description", "")
                        except:
                            pass
                    
                    self.voices[voice.name] = voice
    
    def _save_registry(self):
        """Save voice registry to JSON"""
        registry = {
            name: voice.to_dict() 
            for name, voice in self.voices.items()
        }
        
        self.registry_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.registry_path, 'w', encoding='utf-8') as f:
            json.dump(registry, f, indent=2, ensure_ascii=False)
    
    def list_voices(self) -> List[VoiceInfo]:
        """Get list of all voices"""
        return list(self.voices.values())
    
    def get_voice(self, name: str) -> Optional[VoiceInfo]:
        """Get voice by name"""
        return self.voices.get(name)
    
    def get_voice_audio(self, name: str) -> Optional[Path]:
        """Get audio file path for a voice"""
        voice = self.get_voice(name)
        return voice.audio_file if voice else None
    
    def list_by_type(self, voice_type: str) -> List[VoiceInfo]:
        """List voices by type (audio_sample, trained, downloaded)"""
        return [v for v in self.voices.values() if v.voice_type == voice_type]
    
    def refresh(self):
        """Rescan voice directories"""
        self._scan_voices()
    
    def add_voice_sample(
        self,
        name: str,
        audio_file: Path,
        language: str = "hi",
        description: str = ""
    ) -> VoiceInfo:
        """
        Add a new voice sample for cloning
        
        Args:
            name: Voice name
            audio_file: Path to audio sample (10-30 seconds)
            language: Language code
            description: Optional description
        """
        import shutil
        
        # Create voice directory
        voice_dir = AUDIO_SAMPLES_DIR / name
        voice_dir.mkdir(parents=True, exist_ok=True)
        
        # Copy audio file
        dest_file = voice_dir / f"reference{audio_file.suffix}"
        shutil.copy2(audio_file, dest_file)
        
        # Create config
        config = {
            "language": language,
            "description": description,
        }
        with open(voice_dir / "config.json", 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        
        # Create voice info
        voice = VoiceInfo(
            name=name,
            voice_type="audio_sample",
            path=voice_dir,
            audio_file=dest_file,
            language=language,
            description=description,
        )
        
        self.voices[name] = voice
        self._save_registry()
        
        return voice
    
    def preview_voice(self, name: str) -> Optional[Path]:
        """
        Get preview audio for a voice
        Returns the reference audio file path
        """
        voice = self.get_voice(name)
        if voice:
            return voice.audio_file
        return None
    
    def get_voice_info_table(self) -> List[Dict]:
        """Get voice info formatted for display"""
        return [
            {
                "Name": v.name,
                "Type": v.voice_type,
                "Language": v.language,
                "Description": v.description or "-",
            }
            for v in self.voices.values()
        ]


# Singleton instance
_voice_manager: Optional[VoiceManager] = None

def get_voice_manager() -> VoiceManager:
    """Get global voice manager instance"""
    global _voice_manager
    if _voice_manager is None:
        _voice_manager = VoiceManager()
    return _voice_manager
