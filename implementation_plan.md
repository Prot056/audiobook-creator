# 🎧 Audiobook Studio - Implementation Plan (Updated)

> A powerful, terminal-based Python application for creating expressive, multi-character audiobooks

---

## Changes Based on Your Feedback ✅

| Original | Updated |
|----------|---------|
| Separate `config.json` and `characters.json` | Merged into single `characters.json` with all settings |
| AI emotion suggestion | Removed - text is preformatted externally |
| Auto chapter detection | Removed - text is preformatted |
| Export profiles | Removed - not needed |
| GPU support | **CPU-only mode** strictly enforced |
| Voice training in terminal | **Separate GUI app** for voice training |

---

## 🏗️ Project Architecture (Updated)

```
audiobook_studio/
│
├── 📁 voices/                      # All voice management
│   ├── trained/                    # Your custom trained voices (from GUI trainer)
│   ├── audio_samples/              # Quick voice cloning (just provide audio sample!)
│   │   └── [voice_name]/           # Each voice sample folder
│   │       └── reference.wav       # 10-30 sec audio sample
│   ├── downloaded/                 # Voices from online sources
│   └── voice_registry.json         # Master voice catalog
│
├── 📁 projects/                    # All content projects
│   ├── books/                      # Book projects
│   ├── novels/                     # Novel projects
│   └── research/                   # Deep research projects
│       └── [project_name]/         # Each project folder
│           ├── source/             # Original text files
│           ├── formatted/          # Preprocessed text with markers
│           ├── characters.json     # Character voices + project settings (MERGED)
│           ├── chunks/             # Generated audio chunks
│           └── output/             # Final compiled audiobooks
│
├── 📁 voice_trainer/               # SEPARATE GUI APP for voice training
│   ├── app.py                      # GUI application (PyQt/Tkinter)
│   ├── trainer.py                  # Training logic
│   └── datasets/                   # Training audio samples
│
├── 📁 assets/                      # Audio assets (optional)
│   ├── bgm/                        # Background music
│   ├── sfx/                        # Sound effects
│   └── asset_registry.json         # Asset catalog with tags
│
├── 📁 studio/                      # Core terminal application
│   ├── __init__.py
│   ├── main.py                     # Entry point
│   ├── config.py                   # Global configuration (CPU-only)
│   ├── ui/                         # Terminal UI components
│   │   ├── __init__.py
│   │   ├── menu.py                 # Main menu system
│   │   ├── wizard.py               # Project creation wizard
│   │   └── progress.py             # Progress displays
│   ├── core/                       # Core functionality
│   │   ├── __init__.py
│   │   ├── tts_engine.py           # Coqui TTS wrapper (CPU-ONLY)
│   │   ├── voice_manager.py        # Voice listing & preview
│   │   ├── text_parser.py          # Parse preformatted text
│   │   ├── audio_compiler.py       # Chunk & merge operations
│   │   └── asset_manager.py        # BGM/SFX handling
│   └── utils/                      # Utilities
│       ├── __init__.py
│       ├── file_ops.py             # File operations
│       └── audio_utils.py          # Audio processing helpers
│
├── 📁 pdf_controller/              # Your existing PDF controller (separate)
│
├── requirements.txt                # Python dependencies
├── README.md                       # Documentation
└── run.py                          # Quick launcher script
```

---

## 📝 `characters.json` Format (Merged Config)

All project settings + character voice assignments in one file:

```json
{
  "project": {
    "name": "My Novel",
    "type": "novel",
    "language": "hindi",
    "output_format": "mp3",
    "audio_quality": "high"
  },
  "narrator": {
    "voice_id": "hindi_male_1",
    "default_speed": 1.0,
    "default_pitch": 1.0
  },
  "characters": {
    "John": {
      "voice_id": "john_trained",
      "base_speed": 1.0,
      "base_pitch": 1.05,
      "description": "Young male protagonist"
    },
    "Sarah": {
      "voice_id": "sarah_calm",
      "base_speed": 0.95,
      "base_pitch": 1.1,
      "description": "Wise elderly woman"
    }
  },
  "emotions": {
    "calm": { "speed_mod": 0.9, "pitch_mod": 0.95 },
    "angry": { "speed_mod": 1.2, "pitch_mod": 1.1 },
    "sad": { "speed_mod": 0.8, "pitch_mod": 0.9 },
    "excited": { "speed_mod": 1.3, "pitch_mod": 1.15 },
    "whisper": { "speed_mod": 0.7, "pitch_mod": 0.85 },
    "fearful": { "speed_mod": 1.1, "pitch_mod": 1.05 }
  },
  "generation": {
    "chunk_size": 50,
    "crossfade_ms": 200,
    "silence_between_paragraphs_ms": 500
  }
}
```

---

## 🔧 Core Modules (Updated)

### 1. TTS Engine (`tts_engine.py`) - **CPU ONLY**

```python
# Key Features:
# - Coqui TTS with forced CPU mode (no GPU)
# - Multi-language support (Hindi, English, etc.)
# - Emotion parameters from characters.json
# - Chunked generation with progress callbacks

# CPU Enforcement:
import os
os.environ["CUDA_VISIBLE_DEVICES"] = ""  # Disable GPU
import torch
torch.set_num_threads(4)  # Optimize CPU threads
```

---

### 2. Voice Manager (`voice_manager.py`) - Terminal Only

```python
# Key Features (NO training - that's in GUI app):
# - List all available voices
# - Preview voice samples
# - Voice parameter adjustment
# - Import/export voice configurations
```

---

### 2.5 Voice Cloning (`voice_cloner.py`) - Quick Clone from Audio! 🎤

**Ye wo feature hai jo tum chahte ho!**

```python
# Key Features:
# - Give audio sample (10-30 seconds) → Instantly use that voice
# - Uses XTTS v2 model for zero-shot voice cloning
# - NO training required - just reference audio
# - Store cloned voice configs for reuse
# - Works in terminal - no GUI needed

# Example usage:
# voices/
#   └── audio_samples/
#       └── my_friend/
#           ├── reference.wav    # 10-30 sec sample audio
#           └── config.json      # Saved settings
```

**How it works:**
1. You provide audio file (your voice, friend's voice, any voice)
2. XTTS analyzes the audio characteristics  
3. TTS generates speech in that cloned voice
4. Save config for reuse in future projects

**In `characters.json`:**
```json
{
  "characters": {
    "MyFriend": {
      "voice_type": "audio_sample",     // <-- From audio sample
      "reference_audio": "voices/audio_samples/my_friend/reference.wav",
      "language": "hindi"
    }
  }
}
```

---

### 3. Text Parser (`text_parser.py`) - Parse Preformatted Text

```python
# Key Features:
# - Parse your preformatted text files
# - Extract character markers and dialogues
# - Extract emotion markers
# - Extract SFX/BGM cues
# - Generate chunk manifest
# - NO auto-detection (text is already formatted)
```

---

### 4. Voice Trainer GUI (`voice_trainer/app.py`) - SEPARATE APP

```python
# Separate GUI Application for voice training:
# - PyQt6 or Tkinter based GUI
# - Upload training audio samples
# - Configure training parameters
# - Monitor training progress visually
# - Export trained voices to voices/trained/
```

---

## 🖥️ Terminal UI Design (Rich Library)

```
╔══════════════════════════════════════════════════════════════╗
║              🎧 AUDIOBOOK STUDIO v1.0 (CPU Mode)             ║
╠══════════════════════════════════════════════════════════════╣
║                                                              ║
║    [1] 📚 New Project      Create book/novel/research        ║
║    [2] 📂 Open Project     Continue existing project         ║
║    [3] 🎤 Manage Voices    List, preview, configure voices   ║
║    [4] 🎵 Asset Library    Manage BGM & SFX                  ║
║    [5] ⚙️  Settings         Configure preferences             ║
║    [6] 🎓 Voice Trainer    Launch GUI trainer                ║
║    [Q] 🚪 Exit                                               ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝

Select an option: _
```

---

## 📦 Dependencies (CPU Optimized)

```
# requirements.txt
TTS>=0.22.0              # Coqui TTS engine
rich>=13.7.0             # Beautiful terminal UI
pydub>=0.25.1            # Audio processing
PyYAML>=6.0              # Configuration files
click>=8.1.7             # CLI framework
mutagen>=1.47.0          # Audio metadata
soundfile>=0.12.1        # Audio file handling
numpy>=1.24.0            # Numerical operations
torch>=2.0.0             # PyTorch for TTS (CPU version)
torchaudio>=2.0.0        # Audio processing

# For Voice Trainer GUI (separate)
PyQt6>=6.5.0             # GUI framework
```

---

## ✨ Features (Streamlined)

1. **Preformatted Text Processing** - Parse your AI-formatted text files
2. **Resumable Generation** - If generation fails, resume from last chunk
3. **Voice Preview** - Quick preview any voice before assigning
4. **Multi-language** - Hindi, English, and any Coqui-supported language
5. **CPU Optimized** - Runs on any machine, no GPU required
6. **Separate Voice Trainer GUI** - Full graphical interface for training
7. **Template System** - Save and reuse character configurations

---

## 🚀 Execution Order

1. **Setup Foundation**
   - Create folder structure
   - Install CPU-optimized dependencies
   - Create configuration system

2. **Build Terminal Studio**
   - TTS Engine (CPU-only Coqui)
   - Text Parser (for preformatted text)
   - Voice Manager (list, preview)
   - Audio Compiler
   - Asset Manager

3. **Build Terminal UI**
   - Menu system with Rich
   - Project wizard
   - Progress displays

4. **Build Voice Trainer GUI** (Separate)
   - PyQt6/Tkinter GUI
   - Training interface
   - Progress visualization

---

## Verification Plan

### Automated Tests
```bash
# Test TTS engine with CPU mode
python run.py test-tts --text "Hello, this is a test" --voice default

# Verify no GPU usage
python -c "import torch; print('CUDA available:', torch.cuda.is_available())"
# Should output: CUDA available: False
```

### Manual Verification
1. Create a sample project with preformatted text
2. Generate a short audiobook
3. Verify voice switching between characters
4. Test Hindi and English generation
5. Confirm CPU-only execution (no GPU)

---

> Ready to proceed with implementation? 🚀
