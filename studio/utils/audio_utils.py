"""
🎧 Audiobook Studio v3 - Audio Utilities
Helper functions for audio processing
"""
import numpy as np
from pathlib import Path
from typing import Optional, Tuple
import soundfile as sf


def load_audio(path: Path) -> Tuple[np.ndarray, int]:
    """Load audio file and return (data, sample_rate)"""
    data, sr = sf.read(str(path))
    return data, sr


def save_audio(path: Path, data: np.ndarray, sample_rate: int = 22050):
    """Save audio data to file"""
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(path), data, sample_rate)


def get_audio_duration(path: Path) -> float:
    """Get audio duration in seconds"""
    info = sf.info(str(path))
    return info.duration


def normalize_audio(data: np.ndarray, target_db: float = -20.0) -> np.ndarray:
    """Normalize audio to target dB level"""
    rms = np.sqrt(np.mean(data ** 2))
    if rms > 0:
        target_rms = 10 ** (target_db / 20)
        data = data * (target_rms / rms)
    return data


def trim_silence(data: np.ndarray, threshold: float = 0.01) -> np.ndarray:
    """Trim silence from start and end of audio"""
    # Find non-silent regions
    mask = np.abs(data) > threshold
    if not np.any(mask):
        return data
    
    # Find first and last non-silent sample
    start = np.argmax(mask)
    end = len(data) - np.argmax(mask[::-1])
    
    return data[start:end]


def resample_audio(
    data: np.ndarray, 
    original_sr: int, 
    target_sr: int
) -> np.ndarray:
    """Resample audio to new sample rate"""
    from scipy import signal
    
    if original_sr == target_sr:
        return data
    
    # Calculate new length
    new_length = int(len(data) * target_sr / original_sr)
    return signal.resample(data, new_length)


def mix_audio(
    audio1: np.ndarray,
    audio2: np.ndarray,
    audio2_gain: float = 0.3
) -> np.ndarray:
    """Mix two audio arrays with gain control"""
    # Pad shorter array
    max_len = max(len(audio1), len(audio2))
    
    if len(audio1) < max_len:
        audio1 = np.pad(audio1, (0, max_len - len(audio1)))
    if len(audio2) < max_len:
        audio2 = np.pad(audio2, (0, max_len - len(audio2)))
    
    return audio1 + (audio2 * audio2_gain)


def fade_in(data: np.ndarray, duration_samples: int) -> np.ndarray:
    """Apply fade in effect"""
    if duration_samples > len(data):
        duration_samples = len(data)
    
    fade = np.linspace(0, 1, duration_samples)
    data = data.copy()
    data[:duration_samples] = data[:duration_samples] * fade
    return data


def fade_out(data: np.ndarray, duration_samples: int) -> np.ndarray:
    """Apply fade out effect"""
    if duration_samples > len(data):
        duration_samples = len(data)
    
    fade = np.linspace(1, 0, duration_samples)
    data = data.copy()
    data[-duration_samples:] = data[-duration_samples:] * fade
    return data


def generate_silence(duration_seconds: float, sample_rate: int = 22050) -> np.ndarray:
    """Generate silence audio"""
    return np.zeros(int(duration_seconds * sample_rate))
