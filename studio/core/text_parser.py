"""
🎧 Audiobook Studio v3 - Text Parser
Parses preformatted text with markers for TTS processing
"""
import re
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, field


@dataclass
class TextChunk:
    """Represents a parsed text chunk for TTS"""
    chunk_type: str  # 'speech', 'pause', 'sfx', 'bgm'
    text: str = ""
    speaker: str = "narrator"  # narrator or character name
    emotion: str = "neutral"
    speed: float = 1.0
    language: str = "hi"
    
    # For SFX/BGM
    asset_id: str = ""
    volume: float = 1.0
    fade_in: float = 0.0
    fade_out: float = 0.0
    
    # For pause
    duration: float = 0.0  # seconds


class TextParser:
    """
    Parses preformatted text with markers
    
    Supported markers:
    - [narrator: emotion]
    - [character: "name" | emotion: type]
    - [sfx: id | volume: 0-1]
    - [bgm: id | fade_in: Xs | volume: 0-1]
    - [pause: Xs]
    - [speed: 0.5-2.0]
    - [language: code]
    """
    
    # Regex patterns for markers
    PATTERNS = {
        "narrator": re.compile(r'\[narrator:\s*(\w+)\]', re.IGNORECASE),
        "character": re.compile(r'\[character:\s*"([^"]+)"\s*(?:\|\s*emotion:\s*(\w+))?\]', re.IGNORECASE),
        "sfx": re.compile(r'\[sfx:\s*(\w+)(?:\s*\|\s*volume:\s*([\d.]+))?\]', re.IGNORECASE),
        "bgm": re.compile(r'\[bgm:\s*(\w+)(?:\s*\|\s*fade_in:\s*([\d.]+)s?)?(?:\s*\|\s*volume:\s*([\d.]+))?\]', re.IGNORECASE),
        "bgm_stop": re.compile(r'\[bgm:\s*stop(?:\s*\|\s*fade_out:\s*([\d.]+)s?)?\]', re.IGNORECASE),
        "pause": re.compile(r'\[pause:\s*([\d.]+)s?\]', re.IGNORECASE),
        "speed": re.compile(r'\[speed:\s*([\d.]+)\]', re.IGNORECASE),
        "language": re.compile(r'\[language:\s*(\w+(?:-\w+)?)\]', re.IGNORECASE),
    }
    
    def __init__(self):
        self.current_speaker = "narrator"
        self.current_emotion = "neutral"
        self.current_speed = 1.0
        self.current_language = "hi"
    
    def parse(self, text: str) -> List[TextChunk]:
        """
        Parse text with markers into chunks
        
        Args:
            text: Preformatted text with markers
            
        Returns:
            List of TextChunk objects
        """
        chunks = []
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Check for markers
            line_chunks = self._parse_line(line)
            chunks.extend(line_chunks)
        
        return chunks
    
    def _parse_line(self, line: str) -> List[TextChunk]:
        """Parse a single line for markers and text"""
        chunks = []
        remaining = line
        
        while remaining:
            # Find the first marker in remaining text
            earliest_match = None
            earliest_pos = len(remaining)
            earliest_type = None
            
            for marker_type, pattern in self.PATTERNS.items():
                match = pattern.search(remaining)
                if match and match.start() < earliest_pos:
                    earliest_match = match
                    earliest_pos = match.start()
                    earliest_type = marker_type
            
            if earliest_match is None:
                # No more markers, rest is speech
                if remaining.strip():
                    chunks.append(self._create_speech_chunk(remaining.strip()))
                break
            
            # Text before the marker is speech
            if earliest_pos > 0:
                text_before = remaining[:earliest_pos].strip()
                if text_before:
                    chunks.append(self._create_speech_chunk(text_before))
            
            # Process the marker
            marker_chunk = self._process_marker(earliest_type, earliest_match)
            if marker_chunk:
                chunks.append(marker_chunk)
            
            # Continue with remaining text
            remaining = remaining[earliest_match.end():].strip()
        
        return chunks
    
    def _process_marker(self, marker_type: str, match: re.Match) -> Optional[TextChunk]:
        """Process a matched marker and return appropriate chunk"""
        
        if marker_type == "narrator":
            emotion = match.group(1) or "neutral"
            self.current_speaker = "narrator"
            self.current_emotion = emotion.lower()
            return None  # State change only
        
        elif marker_type == "character":
            name = match.group(1)
            emotion = match.group(2) or "neutral"
            self.current_speaker = name
            self.current_emotion = emotion.lower()
            return None  # State change only
        
        elif marker_type == "sfx":
            asset_id = match.group(1)
            volume = float(match.group(2) or 1.0)
            return TextChunk(
                chunk_type="sfx",
                asset_id=asset_id,
                volume=volume,
            )
        
        elif marker_type == "bgm":
            asset_id = match.group(1)
            fade_in = float(match.group(2) or 0.0)
            volume = float(match.group(3) or 0.5)
            return TextChunk(
                chunk_type="bgm",
                asset_id=asset_id,
                fade_in=fade_in,
                volume=volume,
            )
        
        elif marker_type == "bgm_stop":
            fade_out = float(match.group(1) or 0.0)
            return TextChunk(
                chunk_type="bgm",
                asset_id="stop",
                fade_out=fade_out,
            )
        
        elif marker_type == "pause":
            duration = float(match.group(1))
            return TextChunk(
                chunk_type="pause",
                duration=duration,
            )
        
        elif marker_type == "speed":
            self.current_speed = float(match.group(1))
            return None  # State change only
        
        elif marker_type == "language":
            self.current_language = match.group(1).lower()
            return None  # State change only
        
        return None
    
    def _create_speech_chunk(self, text: str) -> TextChunk:
        """Create a speech chunk with current state"""
        return TextChunk(
            chunk_type="speech",
            text=text,
            speaker=self.current_speaker,
            emotion=self.current_emotion,
            speed=self.current_speed,
            language=self.current_language,
        )
    
    def reset_state(self):
        """Reset parser state to defaults"""
        self.current_speaker = "narrator"
        self.current_emotion = "neutral"
        self.current_speed = 1.0
        self.current_language = "hi"


def parse_characters_json(json_path: str) -> Dict[str, Any]:
    """
    Parse characters.json file for project configuration
    
    Returns:
        Dict with 'project', 'narrator', 'characters', 'emotions' keys
    """
    import json
    from pathlib import Path
    
    path = Path(json_path)
    if not path.exists():
        return {}
    
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def get_voice_for_speaker(characters_config: Dict, speaker: str) -> Optional[str]:
    """Get voice ID for a speaker from characters config"""
    if speaker.lower() == "narrator":
        narrator = characters_config.get("narrator", {})
        return narrator.get("voice_id")
    else:
        characters = characters_config.get("characters", {})
        char = characters.get(speaker, {})
        return char.get("voice_id")
