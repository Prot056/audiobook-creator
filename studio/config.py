"""
🎧 Audiobook Studio v3 - Configuration
CPU-only mode with global settings
"""
import os
from pathlib import Path

# ============================================
# CPU ENFORCEMENT - MUST BE FIRST
# ============================================
os.environ["CUDA_VISIBLE_DEVICES"] = ""  # Disable GPU

import torch
torch.set_num_threads(4)  # Optimize CPU threads

# ============================================
# PATH CONFIGURATION
# ============================================
BASE_DIR = Path(__file__).parent.parent
VOICES_DIR = BASE_DIR / "voices"
AUDIO_SAMPLES_DIR = VOICES_DIR / "audio_samples"
TRAINED_VOICES_DIR = VOICES_DIR / "trained"
DOWNLOADED_VOICES_DIR = VOICES_DIR / "downloaded"

PROJECTS_DIR = BASE_DIR / "projects"
BOOKS_DIR = PROJECTS_DIR / "books"
NOVELS_DIR = PROJECTS_DIR / "novels"
RESEARCH_DIR = PROJECTS_DIR / "research"

ASSETS_DIR = BASE_DIR / "assets"
BGM_DIR = ASSETS_DIR / "bgm"
SFX_DIR = ASSETS_DIR / "sfx"

# ============================================
# TTS CONFIGURATION
# ============================================
TTS_MODEL = "tts_models/multilingual/multi-dataset/xtts_v2"
DEFAULT_LANGUAGE = "hi"  # Hindi primary
SUPPORTED_LANGUAGES = ["hi", "en", "es", "fr", "de", "it", "pt", "pl", "tr", "ru", "nl", "cs", "ar", "zh-cn", "ja", "ko"]

# ============================================
# AUDIO CONFIGURATION
# ============================================
AUDIO_FORMAT = "mp3"
SAMPLE_RATE = 22050
CHUNK_SIZE = 50  # sentences per chunk
CROSSFADE_MS = 200
SILENCE_BETWEEN_PARAGRAPHS_MS = 500

# ============================================
# XTTS GENERATION PARAMETERS (Hindi optimized)
# ============================================
XTTS_TEMPERATURE = 0.75
XTTS_REPETITION_PENALTY = 10.0
XTTS_TOP_K = 50
XTTS_TOP_P = 0.85

# ============================================
# EMOTION MODIFIERS
# ============================================
EMOTIONS = {
    "calm": {"speed_mod": 0.9, "pitch_mod": 0.95},
    "angry": {"speed_mod": 1.2, "pitch_mod": 1.1},
    "sad": {"speed_mod": 0.8, "pitch_mod": 0.9},
    "excited": {"speed_mod": 1.3, "pitch_mod": 1.15},
    "whisper": {"speed_mod": 0.7, "pitch_mod": 0.85},
    "fearful": {"speed_mod": 1.1, "pitch_mod": 1.05},
    "neutral": {"speed_mod": 1.0, "pitch_mod": 1.0},
}

# ============================================
# VERSION
# ============================================
VERSION = "3.0.0"
APP_NAME = "Audiobook Studio"
