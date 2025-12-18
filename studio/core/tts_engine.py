"""
🎧 Audiobook Studio v3 - TTS Engine
XTTS v2 wrapper with Hindi normalization and voice cloning
CPU-only mode enforced
"""
import os
import re
import warnings
from pathlib import Path
from typing import Optional, Callable, List
import numpy as np
import soundfile as sf

# Suppress warnings for cleaner output
warnings.filterwarnings("ignore", category=UserWarning)
os.environ["COQUI_TOS_AGREED"] = "1"

from studio.config import (
    XTTS_TEMPERATURE,
    XTTS_REPETITION_PENALTY,
    XTTS_TOP_K,
    XTTS_TOP_P,
    SAMPLE_RATE,
    AUDIO_SAMPLES_DIR,
)


class TTSEngine:
    """XTTS v2 TTS Engine with voice cloning support"""
    
    def __init__(self):
        self.model = None
        self.model_loaded = False
        self._current_voice_path: Optional[Path] = None
        
    def load_model(self, progress_callback: Optional[Callable] = None):
        """Load XTTS v2 model (lazy loading)"""
        if self.model_loaded:
            return
            
        if progress_callback:
            progress_callback("Loading XTTS v2 model...")
            
        from TTS.api import TTS
        
        # Load XTTS v2 model (will use CPU due to config.py enforcement)
        self.model = TTS("tts_models/multilingual/multi-dataset/xtts_v2")
        self.model_loaded = True
        
        if progress_callback:
            progress_callback("Model loaded successfully!")
    
    def synthesize(
        self,
        text: str,
        reference_audio: Path,
        language: str = "hi",
        output_path: Optional[Path] = None,
        emotion: str = "neutral",
        speed: float = 1.0,
        progress_callback: Optional[Callable] = None,
    ) -> np.ndarray:
        """
        Synthesize speech from text using voice cloning
        
        Args:
            text: Text to synthesize (will be normalized if Hindi)
            reference_audio: Path to reference audio for voice cloning (10-30 sec)
            language: Language code (hi, en, etc.)
            output_path: Optional path to save audio
            emotion: Emotion name from config
            speed: Speech speed modifier
            progress_callback: Optional progress reporting callback
            
        Returns:
            Audio as numpy array
        """
        self.load_model(progress_callback)
        
        # Normalize Hindi text
        if language == "hi":
            text = normalize_hindi(text)
            
        if progress_callback:
            progress_callback(f"Generating speech: {text[:50]}...")
        
        # Generate with XTTS v2
        wav = self.model.tts(
            text=text,
            speaker_wav=str(reference_audio),
            language=language,
            temperature=XTTS_TEMPERATURE,
            repetition_penalty=XTTS_REPETITION_PENALTY,
            top_k=XTTS_TOP_K,
            top_p=XTTS_TOP_P,
        )
        
        # Convert to numpy array
        audio = np.array(wav, dtype=np.float32)
        
        # Apply speed modification if not 1.0
        if speed != 1.0:
            audio = self._modify_speed(audio, speed)
        
        # Save if output path provided
        if output_path:
            sf.write(str(output_path), audio, SAMPLE_RATE)
            if progress_callback:
                progress_callback(f"Saved to: {output_path}")
        
        return audio
    
    def _modify_speed(self, audio: np.ndarray, speed: float) -> np.ndarray:
        """Modify audio playback speed using resampling"""
        import scipy.signal as signal
        
        # Resample to change speed
        new_length = int(len(audio) / speed)
        return signal.resample(audio, new_length)
    
    def synthesize_chunks(
        self,
        chunks: List[dict],
        reference_audio: Path,
        output_dir: Path,
        language: str = "hi",
        progress_callback: Optional[Callable] = None,
    ) -> List[Path]:
        """
        Synthesize multiple text chunks
        
        Args:
            chunks: List of chunk dicts with 'text', 'emotion', 'speed' keys
            reference_audio: Path to reference voice audio
            output_dir: Directory to save chunk audio files
            language: Language code
            progress_callback: Progress callback
            
        Returns:
            List of generated audio file paths
        """
        self.load_model(progress_callback)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        audio_paths = []
        total = len(chunks)
        
        for i, chunk in enumerate(chunks):
            if progress_callback:
                progress_callback(f"Processing chunk {i+1}/{total}")
            
            text = chunk.get("text", "")
            if not text.strip():
                continue
                
            emotion = chunk.get("emotion", "neutral")
            speed = chunk.get("speed", 1.0)
            
            output_path = output_dir / f"chunk_{i:04d}.wav"
            
            # Handle retries for gibberish detection
            max_retries = 2
            for attempt in range(max_retries):
                audio = self.synthesize(
                    text=text,
                    reference_audio=reference_audio,
                    language=language,
                    output_path=output_path,
                    emotion=emotion,
                    speed=speed,
                )
                
                # Basic gibberish detection (duration check)
                if self._check_audio_quality(audio, text, language):
                    break
                elif attempt < max_retries - 1:
                    if progress_callback:
                        progress_callback(f"Regenerating chunk {i+1} (quality check failed)")
            
            audio_paths.append(output_path)
        
        return audio_paths
    
    def _check_audio_quality(self, audio: np.ndarray, text: str, language: str) -> bool:
        """
        Basic audio quality check based on duration
        Hindi: ~4-6 chars per second average
        English: ~10-15 chars per second average
        """
        duration = len(audio) / SAMPLE_RATE
        char_count = len(text)
        
        if language == "hi":
            expected_min = char_count / 8  # Very fast
            expected_max = char_count / 2  # Very slow
        else:
            expected_min = char_count / 20
            expected_max = char_count / 5
        
        # Check if duration is within reasonable bounds
        return expected_min <= duration <= expected_max
    
    def list_available_voices(self) -> List[dict]:
        """List all available voice samples"""
        voices = []
        
        if AUDIO_SAMPLES_DIR.exists():
            for voice_dir in AUDIO_SAMPLES_DIR.iterdir():
                if voice_dir.is_dir():
                    # Look for audio files
                    audio_files = list(voice_dir.glob("*.mp3")) + list(voice_dir.glob("*.wav"))
                    if audio_files:
                        voices.append({
                            "name": voice_dir.name,
                            "path": voice_dir,
                            "audio_file": audio_files[0],
                        })
        
        return voices
    
    def test(self, text: str = "नमस्ते, यह एक परीक्षण है।"):
        """Quick test of TTS engine"""
        voices = self.list_available_voices()
        if not voices:
            print("No voices found in audio_samples/")
            return
        
        voice = voices[0]
        print(f"Using voice: {voice['name']}")
        print(f"Reference: {voice['audio_file']}")
        print(f"Text: {text}")
        
        output = Path("test_output.wav")
        self.synthesize(
            text=text,
            reference_audio=voice['audio_file'],
            language="hi",
            output_path=output,
            progress_callback=print,
        )
        print(f"Output saved to: {output}")


# ============================================
# HINDI TEXT NORMALIZATION
# ============================================

def normalize_hindi(text: str) -> str:
    """
    Normalize Hindi text for better TTS quality
    Following hindi_gibberish_control.md guidelines
    """
    # 1. Replace dangerous conjuncts
    text = text.replace("क्ष", "क्श")
    text = text.replace("ज्ञ", "ग्य")
    text = text.replace("श्र", "शर")
    text = text.replace("त्र", "तर")
    
    # 2. Remove nukta characters (map to base)
    nukta_map = {
        "ज़": "ज",
        "फ़": "फ",
        "क़": "क",
        "ख़": "ख",
        "ग़": "ग",
        "ड़": "ड",
        "ढ़": "ढ",
    }
    for old, new in nukta_map.items():
        text = text.replace(old, new)
    
    # 3. Remove zero-width characters
    text = text.replace("\u200b", "")  # Zero-width space
    text = text.replace("\u200c", "")  # Zero-width non-joiner
    text = text.replace("\u200d", "")  # Zero-width joiner
    text = text.replace("\ufeff", "")  # BOM
    
    # 4. Normalize punctuation
    # Replace fancy punctuation with simple ones
    text = text.replace("…", "...")
    text = text.replace("–", "-")
    text = text.replace("—", "-")
    text = text.replace(""", '"')
    text = text.replace(""", '"')
    text = text.replace("'", "'")
    text = text.replace("'", "'")
    
    # 5. Ensure Hindi sentences end with danda if no other punctuation
    # Split by common sentence enders and add danda where missing
    sentences = split_hindi_sentences(text)
    normalized_sentences = []
    
    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue
        # If Hindi text doesn't end with punctuation, add danda
        if sentence and not sentence[-1] in ".।?!":
            # Check if it contains Devanagari
            if re.search(r'[\u0900-\u097F]', sentence):
                sentence = sentence + "।"
        normalized_sentences.append(sentence)
    
    return " ".join(normalized_sentences)


def split_hindi_sentences(text: str, max_words: int = 15) -> List[str]:
    """
    Split Hindi text into sentences, ensuring max words per sentence
    Following guideline: 12-15 words maximum per sentence
    """
    # First split by obvious sentence boundaries
    sentence_enders = r'[।.?!]+'
    raw_sentences = re.split(sentence_enders, text)
    
    result = []
    for sentence in raw_sentences:
        sentence = sentence.strip()
        if not sentence:
            continue
            
        words = sentence.split()
        
        if len(words) <= max_words:
            result.append(sentence)
        else:
            # Split long sentences at natural break points (commas, etc)
            current_chunk = []
            for word in words:
                current_chunk.append(word)
                if len(current_chunk) >= max_words:
                    result.append(" ".join(current_chunk))
                    current_chunk = []
            if current_chunk:
                result.append(" ".join(current_chunk))
    
    return result


def add_pause_markers(text: str) -> str:
    """
    Convert natural pause indicators to TTS-friendly format
    Ellipsis (...) becomes a prosodic pause
    """
    # Ensure exactly 3 dots for pauses
    text = re.sub(r'\.{4,}', '...', text)
    text = re.sub(r'\.{2}', '...', text)
    
    return text
