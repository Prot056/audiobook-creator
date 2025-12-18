"""
🎧 Audiobook Studio v3 - File Operations
Utility functions for file handling
"""
import shutil
from pathlib import Path
from typing import List, Optional


def ensure_dir(path: Path) -> Path:
    """Ensure directory exists"""
    path.mkdir(parents=True, exist_ok=True)
    return path


def copy_file(src: Path, dest: Path) -> Path:
    """Copy a file"""
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)
    return dest


def move_file(src: Path, dest: Path) -> Path:
    """Move a file"""
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(src, dest)
    return dest


def list_files(directory: Path, extensions: List[str] = None) -> List[Path]:
    """List files in directory with optional extension filter"""
    if not directory.exists():
        return []
    
    files = []
    for item in directory.iterdir():
        if item.is_file():
            if extensions is None or item.suffix.lower() in extensions:
                files.append(item)
    
    return sorted(files)


def get_file_size_mb(path: Path) -> float:
    """Get file size in MB"""
    return path.stat().st_size / (1024 * 1024)


def safe_filename(name: str) -> str:
    """Convert string to safe filename"""
    # Remove/replace unsafe characters
    unsafe = '<>:"/\\|?*'
    for char in unsafe:
        name = name.replace(char, '_')
    return name.strip()


def read_text_file(path: Path, encoding: str = 'utf-8') -> str:
    """Read text file content"""
    with open(path, 'r', encoding=encoding) as f:
        return f.read()


def write_text_file(path: Path, content: str, encoding: str = 'utf-8'):
    """Write content to text file"""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w', encoding=encoding) as f:
        f.write(content)
