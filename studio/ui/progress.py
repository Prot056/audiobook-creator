"""
🎧 Audiobook Studio v3 - Progress Display
Rich-based progress bars and status updates
"""
from rich.console import Console
from rich.progress import (
    Progress,
    SpinnerColumn,
    TextColumn,
    BarColumn,
    TaskProgressColumn,
    TimeRemainingColumn,
    TimeElapsedColumn,
)
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from typing import Optional, Callable


console = Console()


class ProgressDisplay:
    """Rich-based progress display for long operations"""
    
    def __init__(self, description: str = "Processing"):
        self.description = description
        self.progress: Optional[Progress] = None
        self.task_id = None
    
    def start(self, total: int = 100):
        """Start the progress display"""
        self.progress = Progress(
            SpinnerColumn(),
            TextColumn("[bold blue]{task.description}"),
            BarColumn(bar_width=40),
            TaskProgressColumn(),
            TextColumn("•"),
            TimeElapsedColumn(),
            TextColumn("•"),
            TimeRemainingColumn(),
            console=console,
        )
        self.progress.start()
        self.task_id = self.progress.add_task(self.description, total=total)
    
    def update(self, advance: int = 1, description: str = None):
        """Update progress"""
        if self.progress and self.task_id is not None:
            if description:
                self.progress.update(self.task_id, description=description)
            self.progress.update(self.task_id, advance=advance)
    
    def set_description(self, description: str):
        """Update task description"""
        if self.progress and self.task_id is not None:
            self.progress.update(self.task_id, description=description)
    
    def stop(self):
        """Stop the progress display"""
        if self.progress:
            self.progress.stop()
            self.progress = None
            self.task_id = None


class StatusDisplay:
    """Live status display for multi-stage operations"""
    
    def __init__(self):
        self.current_stage = ""
        self.stages_completed = []
        self.live: Optional[Live] = None
        self.total_stages = 0
    
    def start(self, total_stages: int):
        """Start the status display"""
        self.total_stages = total_stages
        self.stages_completed = []
        self.live = Live(self._render(), console=console, refresh_per_second=4)
        self.live.start()
    
    def _render(self) -> Panel:
        """Render the status panel"""
        table = Table(show_header=False, box=None, padding=(0, 1))
        table.add_column("Status", style="bold")
        table.add_column("Stage", style="white")
        
        # Completed stages
        for stage in self.stages_completed:
            table.add_row("[green]✓[/]", f"[dim]{stage}[/]")
        
        # Current stage
        if self.current_stage:
            table.add_row("[yellow]⟳[/]", f"[bold]{self.current_stage}[/]")
        
        # Remaining count
        remaining = self.total_stages - len(self.stages_completed) - (1 if self.current_stage else 0)
        if remaining > 0:
            table.add_row("[dim]○[/]", f"[dim]{remaining} remaining...[/]")
        
        return Panel(
            table,
            title="[bold cyan]🎧 Generation Status[/]",
            border_style="cyan",
        )
    
    def set_stage(self, stage: str):
        """Set current stage"""
        if self.current_stage:
            self.stages_completed.append(self.current_stage)
        self.current_stage = stage
        if self.live:
            self.live.update(self._render())
    
    def complete_stage(self, stage: str = None):
        """Mark a stage as complete"""
        if stage:
            self.stages_completed.append(stage)
        elif self.current_stage:
            self.stages_completed.append(self.current_stage)
            self.current_stage = ""
        if self.live:
            self.live.update(self._render())
    
    def stop(self, success: bool = True):
        """Stop the status display"""
        if self.live:
            self.live.stop()
            self.live = None
        
        if success:
            console.print("\n[bold green]✓ All stages completed![/]")
        else:
            console.print("\n[bold red]✗ Process stopped[/]")


def simple_progress(iterable, description: str = "Processing"):
    """Simple progress wrapper for iterables"""
    with Progress(
        SpinnerColumn(),
        TextColumn("[bold blue]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console,
    ) as progress:
        task = progress.add_task(description, total=len(iterable))
        for item in iterable:
            yield item
            progress.update(task, advance=1)


def show_model_loading():
    """Display model loading spinner"""
    with console.status("[bold green]Loading XTTS v2 model...", spinner="dots"):
        yield


class TTSProgressCallback:
    """Callback class for TTS progress updates"""
    
    def __init__(self, progress: ProgressDisplay):
        self.progress = progress
    
    def __call__(self, message: str):
        """Update progress with message"""
        self.progress.set_description(message)
