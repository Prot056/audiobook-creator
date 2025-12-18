"""
🎧 Audiobook Studio v3 - Emotion Manager
Manages emotion configurations and modifiers for TTS generation
"""
from typing import Dict, Optional
from dataclasses import dataclass
from studio.config import EMOTIONS


@dataclass
class EmotionConfig:
    """Configuration for an emotion"""
    name: str
    speed_mod: float  # Speed modifier (1.0 = normal)
    pitch_mod: float  # Pitch modifier (1.0 = normal)
    description: str = ""
    

class EmotionManager:
    """Manages emotion configurations for TTS"""
    
    def __init__(self):
        # Load default emotions from config
        self.emotions: Dict[str, EmotionConfig] = {}
        self._load_default_emotions()
    
    def _load_default_emotions(self):
        """Load emotions from config.py"""
        descriptions = {
            "calm": "Relaxed and peaceful tone",
            "angry": "Aggressive and forceful tone",
            "sad": "Melancholic and sorrowful tone",
            "excited": "Enthusiastic and energetic tone",
            "whisper": "Soft and secretive tone",
            "fearful": "Anxious and scared tone",
            "neutral": "Normal conversational tone",
        }
        
        for name, params in EMOTIONS.items():
            self.emotions[name] = EmotionConfig(
                name=name,
                speed_mod=params["speed_mod"],
                pitch_mod=params["pitch_mod"],
                description=descriptions.get(name, ""),
            )
    
    def get_emotion(self, name: str) -> Optional[EmotionConfig]:
        """Get emotion configuration by name"""
        return self.emotions.get(name.lower())
    
    def get_modifiers(self, emotion_name: str) -> Dict[str, float]:
        """Get speed and pitch modifiers for an emotion"""
        emotion = self.get_emotion(emotion_name)
        if emotion:
            return {
                "speed_mod": emotion.speed_mod,
                "pitch_mod": emotion.pitch_mod,
            }
        # Return neutral if emotion not found
        return {"speed_mod": 1.0, "pitch_mod": 1.0}
    
    def add_emotion(
        self,
        name: str,
        speed_mod: float,
        pitch_mod: float,
        description: str = ""
    ):
        """Add a custom emotion"""
        self.emotions[name.lower()] = EmotionConfig(
            name=name.lower(),
            speed_mod=speed_mod,
            pitch_mod=pitch_mod,
            description=description,
        )
    
    def list_emotions(self) -> list:
        """List all available emotions"""
        return list(self.emotions.keys())
    
    def get_emotion_details(self) -> Dict[str, dict]:
        """Get detailed info for all emotions"""
        return {
            name: {
                "speed_mod": cfg.speed_mod,
                "pitch_mod": cfg.pitch_mod,
                "description": cfg.description,
            }
            for name, cfg in self.emotions.items()
        }
    
    def apply_emotion_to_text(self, text: str, emotion: str) -> Dict:
        """
        Prepare text with emotion modifiers for TTS
        
        Returns:
            Dict with 'text', 'speed', 'pitch' keys
        """
        mods = self.get_modifiers(emotion)
        return {
            "text": text,
            "emotion": emotion,
            "speed": mods["speed_mod"],
            "pitch": mods["pitch_mod"],
        }


# Singleton instance for global access
_emotion_manager: Optional[EmotionManager] = None

def get_emotion_manager() -> EmotionManager:
    """Get global emotion manager instance"""
    global _emotion_manager
    if _emotion_manager is None:
        _emotion_manager = EmotionManager()
    return _emotion_manager
