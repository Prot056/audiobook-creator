"""
🎧 Audiobook Studio v3 - Main Entry Point
Terminal application main loop
"""
import sys
from pathlib import Path

# Ensure studio package is importable
sys.path.insert(0, str(Path(__file__).parent.parent))

from studio.ui.menu import (
    show_main_menu,
    show_voice_table,
    show_asset_table,
    show_success,
    show_error,
    show_info,
    wait_for_key,
    clear_screen,
    prompt_confirm,
)
from studio.ui.wizard import (
    create_project_wizard,
    open_project_wizard,
    add_character_wizard,
    list_projects,
)
from studio.ui.progress import ProgressDisplay, StatusDisplay
from studio.core.voice_manager import get_voice_manager
from studio.core.asset_manager import get_asset_manager
from studio.core.tts_engine import TTSEngine
from studio.core.text_parser import TextParser, TextChunk
from studio.core.audio_compiler import AudioCompiler


def handle_new_project():
    """Handle new project creation"""
    project = create_project_wizard()
    if project:
        show_success(f"Project '{project['name']}' is ready!")
    wait_for_key()


def handle_open_project():
    """Handle opening existing project"""
    project = open_project_wizard()
    if project:
        show_info(f"Working with: {project['path']}")
        # Show project menu
        handle_project_menu(project)
    wait_for_key()


def handle_project_menu(project: dict):
    """Sub-menu for project operations"""
    from rich.console import Console
    from rich.prompt import Prompt
    
    console = Console()
    
    while True:
        console.print(f"\n[bold cyan]Project: {project['name']}[/]")
        console.print("  [1] 📝 View/Edit characters")
        console.print("  [2] 🎤 Generate audiobook")
        console.print("  [3] 📂 Open folder")
        console.print("  [B] ⬅️  Back")
        
        choice = Prompt.ask("Select", choices=["1", "2", "3", "b", "B"], default="b")
        
        if choice.lower() == "b":
            break
        elif choice == "1":
            add_character_wizard(project['path'])
        elif choice == "2":
            generate_audiobook(project)
        elif choice == "3":
            import subprocess
            subprocess.run(['explorer', str(project['path'])])


def generate_audiobook(project: dict):
    """Generate audiobook for a project"""
    from rich.console import Console
    console = Console()
    
    project_path = project['path']
    formatted_dir = project_path / "formatted"
    chunks_dir = project_path / "chunks"
    output_dir = project_path / "output"
    
    # Find formatted text files
    text_files = list(formatted_dir.glob("*.txt"))
    
    if not text_files:
        show_error(f"No text files found in {formatted_dir}")
        show_info("Add your preformatted text files there first.")
        return
    
    show_info(f"Found {len(text_files)} text file(s)")
    
    # Get voice configuration
    config = project.get('config', {})
    narrator_config = config.get('narrator', {})
    narrator_voice = narrator_config.get('voice_id')
    language = config.get('project', {}).get('language', 'hi')
    
    # Find voice audio
    voice_manager = get_voice_manager()
    voice = voice_manager.get_voice(narrator_voice) if narrator_voice else None
    
    if not voice:
        voices = voice_manager.list_voices()
        if voices:
            voice = voices[0]
            show_info(f"Using default voice: {voice.name}")
        else:
            show_error("No voices available. Add voice samples to voices/audio_samples/")
            return
    
    reference_audio = voice.audio_file
    show_info(f"Reference voice: {reference_audio}")
    
    # Initialize TTS engine
    tts = TTSEngine()
    parser = TextParser()
    compiler = AudioCompiler()
    
    status = StatusDisplay()
    status.start(total_stages=4)
    
    try:
        # Stage 1: Load model
        status.set_stage("Loading XTTS v2 model")
        tts.load_model(progress_callback=lambda m: console.print(f"  [dim]{m}[/]"))
        status.complete_stage()
        
        # Stage 2: Parse text
        status.set_stage("Parsing text files")
        all_chunks = []
        for text_file in text_files:
            with open(text_file, 'r', encoding='utf-8') as f:
                content = f.read()
            chunks = parser.parse(content)
            all_chunks.extend(chunks)
        show_info(f"Parsed {len(all_chunks)} chunks")
        status.complete_stage()
        
        # Stage 3: Generate audio chunks
        status.set_stage("Generating audio chunks")
        speech_chunks = [c for c in all_chunks if c.chunk_type == "speech"]
        
        progress = ProgressDisplay("Generating speech")
        progress.start(total=len(speech_chunks))
        
        audio_chunks = []
        for i, chunk in enumerate(speech_chunks):
            if not chunk.text.strip():
                progress.update()
                continue
            
            output_file = chunks_dir / f"chunk_{i:04d}.wav"
            
            try:
                tts.synthesize(
                    text=chunk.text,
                    reference_audio=reference_audio,
                    language=chunk.language or language,
                    output_path=output_file,
                    emotion=chunk.emotion,
                    speed=chunk.speed,
                )
                audio_chunks.append(output_file)
            except Exception as e:
                console.print(f"  [red]Error on chunk {i}: {e}[/]")
            
            progress.update()
        
        progress.stop()
        status.complete_stage()
        
        # Stage 4: Compile final audio
        status.set_stage("Compiling final audiobook")
        
        output_format = config.get('project', {}).get('output_format', 'mp3')
        output_file = output_dir / f"{project['name']}.{output_format}"
        
        compiler.compile_chunks(
            chunk_paths=audio_chunks,
            output_path=output_file,
            progress_callback=lambda m: console.print(f"  [dim]{m}[/]"),
        )
        
        status.complete_stage()
        status.stop(success=True)
        
        show_success(f"Audiobook created: {output_file}")
        
    except Exception as e:
        status.stop(success=False)
        show_error(f"Generation failed: {e}")
        import traceback
        console.print(f"[dim]{traceback.format_exc()}[/]")


def handle_manage_voices():
    """Handle voice management"""
    voice_manager = get_voice_manager()
    voice_manager.refresh()
    
    voices = voice_manager.get_voice_info_table()
    show_voice_table(voices)
    
    wait_for_key()


def handle_asset_library():
    """Handle asset library"""
    asset_manager = get_asset_manager()
    asset_manager.refresh()
    
    assets = asset_manager.get_asset_table()
    show_asset_table(assets)
    
    wait_for_key()


def handle_settings():
    """Handle settings"""
    from rich.console import Console
    from studio.config import (
        VERSION, TTS_MODEL, DEFAULT_LANGUAGE,
        XTTS_TEMPERATURE, XTTS_REPETITION_PENALTY,
    )
    
    console = Console()
    
    console.print("\n[bold cyan]⚙️ Current Settings[/]")
    console.print(f"  Version: {VERSION}")
    console.print(f"  TTS Model: {TTS_MODEL}")
    console.print(f"  Default Language: {DEFAULT_LANGUAGE}")
    console.print(f"  Temperature: {XTTS_TEMPERATURE}")
    console.print(f"  Repetition Penalty: {XTTS_REPETITION_PENALTY}")
    console.print(f"\n[dim]Settings are configured in studio/config.py[/]")
    
    wait_for_key()


def main():
    """Main application loop"""
    from rich.console import Console
    console = Console()
    
    try:
        while True:
            clear_screen()
            choice = show_main_menu()
            
            if choice == "1":
                handle_new_project()
            elif choice == "2":
                handle_open_project()
            elif choice == "3":
                handle_manage_voices()
            elif choice == "4":
                handle_asset_library()
            elif choice == "5":
                # Quick generate - open project first
                project = open_project_wizard()
                if project:
                    generate_audiobook(project)
                    wait_for_key()
            elif choice == "6":
                handle_settings()
            elif choice == "q":
                if prompt_confirm("Exit Audiobook Studio?"):
                    console.print("\n[bold cyan]👋 Goodbye![/]")
                    break
    
    except KeyboardInterrupt:
        console.print("\n[bold yellow]Interrupted. Goodbye![/]")
    except Exception as e:
        show_error(f"Unexpected error: {e}")
        import traceback
        console.print(traceback.format_exc())


if __name__ == "__main__":
    main()
