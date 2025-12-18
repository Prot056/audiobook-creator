"""
🎧 Audiobook Studio v3 - Project Wizard
Interactive project creation wizard
"""
import json
from pathlib import Path
from typing import Dict, Optional, List

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm

from studio.config import (
    PROJECTS_DIR,
    BOOKS_DIR,
    NOVELS_DIR,
    RESEARCH_DIR,
)
from studio.ui.menu import (
    show_banner,
    show_voice_table,
    prompt_text,
    prompt_confirm,
    show_success,
    show_error,
    show_info,
)
from studio.core.voice_manager import get_voice_manager


console = Console()


def create_project_wizard() -> Optional[Dict]:
    """
    Interactive wizard to create a new project
    
    Returns:
        Project configuration dict or None if cancelled
    """
    console.print("\n[bold cyan]═══ 📝 New Project Wizard ═══[/]\n")
    
    # Step 1: Project name
    project_name = prompt_text("Project name", "my_audiobook")
    if not project_name:
        show_error("Project name is required")
        return None
    
    # Sanitize name
    project_name = project_name.strip().replace(" ", "_").lower()
    
    # Step 2: Project type
    console.print("\n[bold]Project Type:[/]")
    console.print("  [1] 📖 Book")
    console.print("  [2] 📚 Novel")
    console.print("  [3] 🔬 Research")
    
    type_choice = Prompt.ask("Select", choices=["1", "2", "3"], default="1")
    project_type = {"1": "books", "2": "novels", "3": "research"}[type_choice]
    
    # Step 3: Language
    console.print("\n[bold]Primary Language:[/]")
    console.print("  [1] 🇮🇳 Hindi (hi)")
    console.print("  [2] 🇺🇸 English (en)")
    console.print("  [3] 🌐 Other")
    
    lang_choice = Prompt.ask("Select", choices=["1", "2", "3"], default="1")
    if lang_choice == "3":
        language = prompt_text("Language code (e.g., es, fr, de)", "hi")
    else:
        language = {"1": "hi", "2": "en"}[lang_choice]
    
    # Step 4: Voice selection
    console.print("\n[bold]Voice Configuration:[/]")
    voice_manager = get_voice_manager()
    voices = voice_manager.get_voice_info_table()
    
    if voices:
        show_voice_table(voices)
        narrator_voice = prompt_text("Narrator voice name", voices[0]["Name"])
    else:
        show_info("No voices found. You can add them later to voices/audio_samples/")
        narrator_voice = ""
    
    # Step 5: Output format
    console.print("\n[bold]Output Format:[/]")
    console.print("  [1] 🎵 MP3 (smaller size)")
    console.print("  [2] 🎹 WAV (higher quality)")
    
    format_choice = Prompt.ask("Select", choices=["1", "2"], default="1")
    output_format = {"1": "mp3", "2": "wav"}[format_choice]
    
    # Create project directory
    type_dirs = {
        "books": BOOKS_DIR,
        "novels": NOVELS_DIR,
        "research": RESEARCH_DIR,
    }
    
    project_dir = type_dirs[project_type] / project_name
    
    if project_dir.exists():
        if not prompt_confirm(f"Project '{project_name}' already exists. Overwrite?", default=False):
            return None
    
    # Create directories
    project_dir.mkdir(parents=True, exist_ok=True)
    (project_dir / "source").mkdir(exist_ok=True)
    (project_dir / "formatted").mkdir(exist_ok=True)
    (project_dir / "chunks").mkdir(exist_ok=True)
    (project_dir / "output").mkdir(exist_ok=True)
    
    # Create characters.json
    characters_config = {
        "project": {
            "name": project_name,
            "type": project_type,
            "language": language,
            "output_format": output_format,
            "audio_quality": "high",
        },
        "narrator": {
            "voice_id": narrator_voice,
            "default_speed": 1.0,
            "default_emotion": "neutral",
        },
        "characters": {},
        "emotions": {
            "calm": {"speed_mod": 0.9, "pitch_mod": 0.95},
            "angry": {"speed_mod": 1.2, "pitch_mod": 1.1},
            "sad": {"speed_mod": 0.8, "pitch_mod": 0.9},
            "excited": {"speed_mod": 1.3, "pitch_mod": 1.15},
            "whisper": {"speed_mod": 0.7, "pitch_mod": 0.85},
            "fearful": {"speed_mod": 1.1, "pitch_mod": 1.05},
            "neutral": {"speed_mod": 1.0, "pitch_mod": 1.0},
        },
        "generation": {
            "chunk_size": 50,
            "crossfade_ms": 200,
            "silence_between_paragraphs_ms": 500,
        }
    }
    
    with open(project_dir / "characters.json", 'w', encoding='utf-8') as f:
        json.dump(characters_config, f, indent=2, ensure_ascii=False)
    
    # Create sample formatted text
    sample_text = f"""[narrator: neutral]
यह एक नमूना पाठ है। अपनी सामग्री यहाँ जोड़ें।

[pause: 2s]

[narrator: calm]
आप भावनाओं और पात्रों को इस प्रकार चिह्नित कर सकते हैं।

[character: "Example" | emotion: excited]
"यह एक संवाद का उदाहरण है!"
"""
    
    with open(project_dir / "formatted" / "sample.txt", 'w', encoding='utf-8') as f:
        f.write(sample_text)
    
    show_success(f"Project created: {project_dir}")
    console.print(f"\n[dim]Next steps:[/]")
    console.print(f"  1. Add your preformatted text to: {project_dir / 'formatted'}")
    console.print(f"  2. Configure characters in: {project_dir / 'characters.json'}")
    console.print(f"  3. Use 'Generate Audio' from main menu")
    
    return {
        "name": project_name,
        "type": project_type,
        "path": project_dir,
        "config": characters_config,
    }


def add_character_wizard(project_dir: Path) -> bool:
    """Add a character to project's characters.json"""
    config_path = project_dir / "characters.json"
    
    if not config_path.exists():
        show_error("characters.json not found")
        return False
    
    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    console.print("\n[bold cyan]═══ 👤 Add Character ═══[/]\n")
    
    # Character name
    char_name = prompt_text("Character name")
    if not char_name:
        return False
    
    # Voice selection
    voice_manager = get_voice_manager()
    voices = voice_manager.get_voice_info_table()
    
    if voices:
        show_voice_table(voices)
        voice_id = prompt_text("Voice name", voices[0]["Name"])
    else:
        voice_id = prompt_text("Voice ID (manual)")
    
    # Base settings
    base_speed = float(prompt_text("Base speed (0.5-2.0)", "1.0"))
    default_emotion = prompt_text("Default emotion", "neutral")
    description = prompt_text("Description (optional)", "")
    
    # Add to config
    config["characters"][char_name] = {
        "voice_id": voice_id,
        "base_speed": base_speed,
        "default_emotion": default_emotion,
        "description": description,
    }
    
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
    
    show_success(f"Character '{char_name}' added")
    return True


def list_projects() -> List[Dict]:
    """List all projects across all types"""
    projects = []
    
    for type_name, type_dir in [("books", BOOKS_DIR), ("novels", NOVELS_DIR), ("research", RESEARCH_DIR)]:
        if type_dir.exists():
            for project_dir in type_dir.iterdir():
                if project_dir.is_dir():
                    config_path = project_dir / "characters.json"
                    status = "configured" if config_path.exists() else "new"
                    
                    projects.append({
                        "name": project_dir.name,
                        "type": type_name,
                        "path": project_dir,
                        "status": status,
                    })
    
    return projects


def open_project_wizard() -> Optional[Dict]:
    """Interactive wizard to open an existing project"""
    projects = list_projects()
    
    if not projects:
        show_info("No projects found. Create one first!")
        return None
    
    console.print("\n[bold cyan]═══ 📂 Open Project ═══[/]\n")
    
    # Display projects
    from studio.ui.menu import show_projects_list
    show_projects_list(projects)
    
    # Select project
    choices = [str(i) for i in range(1, len(projects) + 1)]
    choice = Prompt.ask("Select project number", choices=choices) 
    
    selected = projects[int(choice) - 1]
    
    # Load config
    config_path = selected["path"] / "characters.json"
    if config_path.exists():
        with open(config_path, 'r', encoding='utf-8') as f:
            selected["config"] = json.load(f)
    
    show_success(f"Opened: {selected['name']}")
    
    return selected
