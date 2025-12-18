#!/usr/bin/env python
"""
🎧 Audiobook Studio v3 - Quick Launcher
Run this file to start the application
"""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

if __name__ == "__main__":
    from studio.main import main
    main()
