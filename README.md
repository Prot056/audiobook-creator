# 🎧 Audiobook Studio v3

A powerful, terminal-based Python application for creating expressive, multi-character audiobooks using Coqui TTS (XTTS v2).

## Features

- 🎤 **Voice Cloning** - Clone voices from 10-30 second audio samples
- 🌐 **Multi-language** - Hindi, English, and 14+ other languages
- 📚 **Project Management** - Organize books, novels, and research projects
- 🎭 **Emotion Support** - Apply emotions to speech (calm, angry, sad, etc.)
- 💻 **CPU-Only Mode** - Runs on any machine, no GPU required
- 🔄 **Resumable Generation** - Continue from where you left off
- 🎵 **BGM/SFX Support** - Add background music and sound effects
- 📊 **Beautiful Terminal UI** - Rich-powered interface

## Quick Start

```bash
# Activate virtual environment
.\venv\Scripts\activate

# Run the application
python run.py
```

## Project Structure

```
audiobook_studio3/
├── voices/              # Voice storage
│   ├── audio_samples/   # Voice cloning samples (10-30 sec)
│   ├── trained/         # Trained voice models
│   └── downloaded/      # Downloaded voices
├── projects/            # Audiobook projects
│   ├── books/
│   ├── novels/
│   └── research/
├── assets/              # BGM and SFX
├── studio/              # Application code
└── run.py               # Quick launcher
```

## Text Format

Use markers in your preformatted text:

```markdown
[narrator: calm]
It was a quiet evening.

[character: "John" | emotion: excited]
"Did you hear that news?"

[sfx: door_creak | volume: 0.7]

[pause: 2s]
```

## Supported Markers

| Marker | Description |
|--------|-------------|
| `[narrator: emotion]` | Narrator speech |
| `[character: "name" \| emotion: type]` | Character dialogue |
| `[sfx: id \| volume: 0-1]` | Sound effect |
| `[bgm: id \| fade_in: Xs]` | Background music |
| `[pause: Xs]` | Silence |
| `[speed: 0.5-2.0]` | Speech speed |
| `[language: code]` | Language switch |

## Languages Supported

Hindi (hi), English (en), Spanish (es), French (fr), German (de), Italian (it), Portuguese (pt), Polish (pl), Turkish (tr), Russian (ru), Dutch (nl), Czech (cs), Arabic (ar), Chinese (zh-cn), Japanese (ja), Korean (ko)

## License

MIT
