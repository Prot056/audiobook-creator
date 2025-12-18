"""
🎧 Audiobook Studio v3 - Terminal Menu
Rich-based main menu system
"""
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, IntPrompt, Confirm
from rich.text import Text
from rich import box

from studio.config import VERSION, APP_NAME


console = Console()


def show_banner():
    """Display the application banner"""
    banner = f"""
    ╔══════════════════════════════════════════════════╗
    ║       🎧 {APP_NAME.upper()} v{VERSION}              ║
    ║              (CPU Mode)                          ║
    ╚══════════════════════════════════════════════════╝
    """
    console.print(banner, style="bold cyan")


def show_main_menu() -> str:
    """Display main menu and get user choice"""
    show_banner()
    
    menu_table = Table(box=box.ROUNDED, show_header=False, padding=(0, 2))
    menu_table.add_column("Option", style="bold yellow")
    menu_table.add_column("Description", style="white")
    
    menu_table.add_row("[1]", "📚 New Project - Create book/novel/research")
    menu_table.add_row("[2]", "📂 Open Project - Continue existing project")
    menu_table.add_row("[3]", "🎤 Manage Voices - List, preview voices")
    menu_table.add_row("[4]", "🎵 Asset Library - Manage BGM & SFX")
    menu_table.add_row("[5]", "🔊 Generate Audio - Create audiobook from project")
    menu_table.add_row("[6]", "⚙️  Settings - Configure preferences")
    menu_table.add_row("[Q]", "🚪 Exit")
    
    panel = Panel(menu_table, title="[bold green]Main Menu[/]", border_style="green")
    console.print(panel)
    
    choice = Prompt.ask(
        "[bold cyan]Select an option[/]",
        choices=["1", "2", "3", "4", "5", "6", "q", "Q"],
        default="1"
    )
    
    return choice.lower()


def show_project_type_menu() -> str:
    """Show project type selection"""
    console.print("\n[bold]Select Project Type:[/]")
    console.print("  [1] 📖 Book")
    console.print("  [2] 📚 Novel")
    console.print("  [3] 🔬 Research")
    
    choice = Prompt.ask(
        "Type",
        choices=["1", "2", "3"],
        default="1"
    )
    
    type_map = {"1": "books", "2": "novels", "3": "research"}
    return type_map[choice]


def show_voice_table(voices: list):
    """Display available voices in a table"""
    if not voices:
        console.print("[yellow]No voices found. Add voice samples to voices/audio_samples/[/]")
        return
    
    table = Table(title="🎤 Available Voices", box=box.ROUNDED)
    table.add_column("Name", style="cyan")
    table.add_column("Type", style="green")
    table.add_column("Language", style="yellow")
    table.add_column("Description", style="white")
    
    for voice in voices:
        table.add_row(
            voice.get("Name", voice.get("name", "")),
            voice.get("Type", voice.get("voice_type", "")),
            voice.get("Language", voice.get("language", "hi")),
            voice.get("Description", voice.get("description", "-")),
        )
    
    console.print(table)


def show_asset_table(assets: list):
    """Display assets in a table"""
    if not assets:
        console.print("[yellow]No assets found. Add audio files to assets/bgm/ or assets/sfx/[/]")
        return
    
    table = Table(title="🎵 Audio Assets", box=box.ROUNDED)
    table.add_column("ID", style="cyan")
    table.add_column("Type", style="green")
    table.add_column("Name", style="white")
    table.add_column("Duration", style="yellow")
    
    for asset in assets:
        table.add_row(
            asset.get("ID", ""),
            asset.get("Type", ""),
            asset.get("Name", ""),
            asset.get("Duration", "-"),
        )
    
    console.print(table)


def show_projects_list(projects: list):
    """Display available projects"""
    if not projects:
        console.print("[yellow]No projects found. Create a new project first.[/]")
        return
    
    table = Table(title="📂 Your Projects", box=box.ROUNDED)
    table.add_column("#", style="bold")
    table.add_column("Name", style="cyan")
    table.add_column("Type", style="green")
    table.add_column("Status", style="yellow")
    
    for i, project in enumerate(projects, 1):
        table.add_row(
            str(i),
            project.get("name", ""),
            project.get("type", ""),
            project.get("status", "new"),
        )
    
    console.print(table)


def prompt_text(message: str, default: str = "") -> str:
    """Prompt for text input"""
    return Prompt.ask(f"[bold cyan]{message}[/]", default=default)


def prompt_int(message: str, default: int = 1) -> int:
    """Prompt for integer input"""
    return IntPrompt.ask(f"[bold cyan]{message}[/]", default=default)


def prompt_confirm(message: str, default: bool = True) -> bool:
    """Prompt for confirmation"""
    return Confirm.ask(f"[bold cyan]{message}[/]", default=default)


def show_success(message: str):
    """Display success message"""
    console.print(f"[bold green]✓[/] {message}")


def show_error(message: str):
    """Display error message"""
    console.print(f"[bold red]✗[/] {message}")


def show_info(message: str):
    """Display info message"""
    console.print(f"[bold blue]ℹ[/] {message}")


def show_warning(message: str):
    """Display warning message"""
    console.print(f"[bold yellow]⚠[/] {message}")


def clear_screen():
    """Clear the terminal screen"""
    console.clear()


def wait_for_key():
    """Wait for user to press Enter"""
    Prompt.ask("\n[dim]Press Enter to continue...[/]", default="")
