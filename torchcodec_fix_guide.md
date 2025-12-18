# 🔧 How We Fixed the `torchcodec` Error (Windows)

This guide documents the exact steps we took to resolve the `RuntimeError: Failed to import torchcodec` or `Could not load libtorchcodec` error when using Coqui XTTS v2.

## 🛑 The Problem

**Error Message:**
```text
RuntimeError: Failed to import torchcodec
...
Could not load libtorchcodec. Likely causes:
1. FFmpeg is not properly installed...
```

**Why it happened:**
- **Coqui XTTS v2** (in `TTS==0.22.0`) relies on `torchaudio`.
- `torchaudio` (newer versions) and [TTS](file:///d:/jxg/books/audiobook_studio2/studio/core/tts_engine.py#44-269) internals use `torchcodec` for faster audio loading.
- `torchcodec` requires **FFmpeg shared libraries (DLLs)** to be present on your system.
- Unlike Linux, Windows does NOT have these by default, and `pip install ffmpeg` is NOT enough (that's just a python wrapper).

---

## ✅ The Solution that Worked

We solved this by installing the native FFmpeg libraries and ensuring the Python environment picked them up.

### Step 1: Install FFmpeg properly (System-level)

The easiest way on Windows is using **Chocolatey** (a package manager).

1.  Open **PowerShell as Administrator**.
2.  Run:
    ```powershell
    choco install ffmpeg -y
    ```
    *(If you don't have Chocolatey, you can download `ffmpeg-release-full-shared.7z` from [gyan.dev](https://www.gyan.dev/ffmpeg/builds/), extract it, and add the `bin` folder to your System PATH).*

3.  **IMPORTANT:** Restart your terminal (VS Code users: kill the terminal with trash icon and open a new one) so the new `PATH` takes effect.

### Step 2: Reinstall TTS with dependencies

Once FFmpeg was in the system PATH, we needed to make sure Python packages linked thereto correctly.

1.  Activate your virtual environment:
    ```powershell
    .\venv\Scripts\Activate.ps1
    ```

2.  Force reinstall TTS and torch libraries to ensure clean linking:
    ```powershell
    pip install --force-reinstall TTS==0.22.0
    ```
    *Note: We specifically stuck with `TTS==0.22.0` as it's the stable version we wanted.*

### Step 3: Verify

Run a quick Python check:

```python
import torch
import torchaudio

# This triggered the error before
# Now it should work silently or just print warnings (which we suppressed)
print("Torchaudio loaded successfully")

from TTS.api import TTS
print("TTS imported successfully")
```

---

## ❌ Workarounds we tried (that failed or were less ideal)

1.  **Forcing `soundfile` backend:**
    - We tried `torchaudio.set_audio_backend("soundfile")`.
    - **Result:** Failed. XTTS v2 internal code hardcodes `load_with_torchcodec` in some places, so changing the global backend wasn't enough.

2.  **Downgrading to TTS 0.17.0:**
    - **Result:** Failed. Old versions didn't have the `XTTS v2` model support we needed.

3.  **Downgrading to PyTorch 2.1.0:**
    - **Result:** Caused compatibility issues with the latest [TTS](file:///d:/jxg/books/audiobook_studio2/studio/core/tts_engine.py#44-269) library features.

---

## 🎯 Summary

**The Fix:** `choco install ffmpeg` + Restart Terminal + `pip install TTS==0.22.0`.
**The Key:** `torchcodec` needs **native FFmpeg DLLs** in your Windows PATH.
