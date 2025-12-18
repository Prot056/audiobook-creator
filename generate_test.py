#!/usr/bin/env python
"""
🎧 Quick Audiobook Generator - Multi-Voice Support
Generates audiobook with different voices for different characters
"""
import sys
import json
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn

console = Console()

def generate_test_audiobook():
    """Generate audiobook for test_story with multiple voices"""
    
    project_path = Path("projects/novels/test_story")
    formatted_dir = project_path / "formatted"
    chunks_dir = project_path / "chunks"
    output_dir = project_path / "output"
    
    # Ensure directories exist
    chunks_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    console.print("\n[bold cyan]🎧 Audiobook Generator (Multi-Voice)[/]\n")
    
    # Step 1: Load characters.json for voice mapping
    console.print("[yellow]Step 1:[/] Loading voice configuration...")
    config_file = project_path / "characters.json"
    with open(config_file, 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    # Build voice map: speaker -> audio file path
    voice_map = {}
    voices_dir = Path("voices/audio_samples/narrator")
    
    # Narrator voice
    narrator_config = config.get("narrator", {})
    narrator_voice_file = narrator_config.get("voice_file", "male_narrator1.mp3")
    voice_map["narrator"] = voices_dir / narrator_voice_file
    console.print(f"  📢 Narrator: {narrator_voice_file}")
    
    # Character voices
    for char_name, char_config in config.get("characters", {}).items():
        voice_file = char_config.get("voice_file", "male_narrator1.mp3")
        voice_map[char_name] = voices_dir / voice_file
        console.print(f"  👤 {char_name}: {voice_file}")
    
    # Step 2: Load text
    console.print("\n[yellow]Step 2:[/] Loading text file...")
    text_file = formatted_dir / "story.txt"
    with open(text_file, 'r', encoding='utf-8') as f:
        content = f.read()
    console.print(f"  ✓ Loaded {len(content)} characters")
    
    # Step 3: Parse text
    console.print("[yellow]Step 3:[/] Parsing markers...")
    from studio.core.text_parser import TextParser
    parser = TextParser()
    chunks = parser.parse(content)
    speech_chunks = [c for c in chunks if c.chunk_type == "speech"]
    pause_chunks = [c for c in chunks if c.chunk_type == "pause"]
    console.print(f"  ✓ Found {len(speech_chunks)} speech chunks, {len(pause_chunks)} pauses")
    
    # Count speakers
    speakers = {}
    for chunk in speech_chunks:
        speaker = chunk.speaker
        speakers[speaker] = speakers.get(speaker, 0) + 1
    console.print(f"  🎤 Speakers: {dict(speakers)}")
    
    # Step 4: Load TTS model
    console.print("\n[yellow]Step 4:[/] Loading XTTS v2 model...")
    from studio.core.tts_engine import TTSEngine
    tts = TTSEngine()
    
    with console.status("[bold green]Loading model...", spinner="dots"):
        tts.load_model()
    console.print("  ✓ Model loaded!")
    
    # Step 5: Generate audio chunks with correct voice per speaker
    console.print(f"\n[yellow]Step 5:[/] Generating {len(speech_chunks)} audio chunks (multi-voice)...")
    
    audio_files = []
    with Progress(
        SpinnerColumn(),
        TextColumn("[bold blue]{task.description}"),
        BarColumn(),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        console=console,
    ) as progress:
        task = progress.add_task("Generating speech", total=len(speech_chunks))
        
        for i, chunk in enumerate(speech_chunks):
            if not chunk.text.strip():
                progress.update(task, advance=1)
                continue
            
            output_file = chunks_dir / f"chunk_{i:04d}.wav"
            
            # Get correct voice for this speaker
            speaker = chunk.speaker
            reference_audio = voice_map.get(speaker)
            
            if not reference_audio or not reference_audio.exists():
                # Fallback to narrator
                reference_audio = voice_map.get("narrator")
                console.print(f"  [dim]Chunk {i}: Using narrator voice for '{speaker}'[/]")
            
            try:
                short_text = chunk.text[:25] + "..." if len(chunk.text) > 25 else chunk.text
                progress.update(task, description=f"[{speaker}] {short_text}")
                
                tts.synthesize(
                    text=chunk.text,
                    reference_audio=reference_audio,
                    language=chunk.language or "hi",
                    output_path=output_file,
                    emotion=chunk.emotion,
                    speed=chunk.speed,
                )
                audio_files.append(output_file)
                
            except Exception as e:
                console.print(f"  [red]Error on chunk {i}: {e}[/]")
            
            progress.update(task, advance=1)
    
    console.print(f"  ✓ Generated {len(audio_files)} audio files")
    
    # Step 6: Compile final audio
    if audio_files:
        console.print("\n[yellow]Step 6:[/] Compiling final audiobook...")
        from studio.core.audio_compiler import AudioCompiler
        compiler = AudioCompiler()
        
        output_file = output_dir / "test_story_multivoice.mp3"
        compiler.compile_chunks(
            chunk_paths=audio_files,
            output_path=output_file,
        )
        console.print(f"  ✓ [bold green]Done! Output: {output_file}[/]")
    else:
        console.print("[red]✗ No audio files to compile[/]")


if __name__ == "__main__":
    try:
        generate_test_audiobook()
    except KeyboardInterrupt:
        console.print("\n[yellow]Cancelled[/]")
    except Exception as e:
        console.print(f"[red]Error: {e}[/]")
        import traceback
        console.print(traceback.format_exc())
