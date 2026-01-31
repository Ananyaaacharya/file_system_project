"""
Professional TUI with folder and locking support.
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich import box
import time

from src.core.filesystem_extended import FileSystem
from src.exceptions import FileSystemError


class SimpleFS_TUI:
    def __init__(self):
        self.console = Console()
        self.fs = FileSystem()
        self.running = False
        
        if os.path.exists("data/filesystem.dat"):
            try:
                self.fs.load_from_disk()
            except Exception:
                pass
    
    def run(self):
        self.running = True
        self.show_banner()
        
        while self.running:
            try:
                self.show_main_screen()
                choice = Prompt.ask("\n[cyan]Select option[/cyan]", default="0")
                self.handle_choice(choice)
            except KeyboardInterrupt:
                self.console.print("\n[yellow]Press 0 to exit[/yellow]")
            except Exception as e:
                self.console.print(f"\n[red]Error: {e}[/red]")
        
        self.shutdown()
    
    def show_banner(self):
        banner = """
[bold cyan]
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║              📁  SimpleFS File System  📁                ║
║                                                           ║
║          With Folders & File Locking Support             ║
║                        Version 2.0                        ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
[/bold cyan]
"""
        self.console.print(banner)
    
    def show_main_screen(self):
        self.console.clear()
        
        # Current directory
        cwd = self.fs.get_current_directory()
        self.console.print(Panel.fit(
            f"[bold cyan]Current Directory:[/bold cyan] [yellow]{cwd}[/yellow]",
            border_style="cyan"
        ))
        
        # List directory contents
        try:
            items = self.fs.list_directory()
        except Exception:
            items = []
        
        table = Table(title="📁 Directory Contents", box=box.ROUNDED, show_header=True, header_style="bold cyan")
        table.add_column("#", style="dim", width=4)
        table.add_column("Type", width=6)
        table.add_column("Name", style="cyan")
        table.add_column("Size", justify="right", style="green")
        table.add_column("Locked", justify="center", style="yellow")
        table.add_column("Modified", style="blue")
        
        if not items:
            table.add_row("", "", "[dim](empty directory)[/dim]", "", "", "")
        else:
            for idx, item in enumerate(sorted(items, key=lambda x: (x['type'], x['name'])), 1):
                icon = "📁" if item['type'] == 'dir' else "📄"
                lock_status = "🔒" if item.get('locked') else ""
                table.add_row(
                    str(idx),
                    icon,
                    item['name'],
                    self._fmt_size(item['size']) if item['type'] == 'file' else "",
                    lock_status,
                    item['modified'][:19]
                )
        
        self.console.print(table)
        
        # Storage stats
        stats = self.fs.get_storage_stats()
        storage_panel = self._create_storage_panel(stats)
        self.console.print(storage_panel)
        
        # Menu
        menu = Table.grid(padding=(0, 2))
        menu.add_column(style="bold yellow")
        menu.add_column(style="white")
        
        menu.add_row("1", "📁 Create Folder")
        menu.add_row("2", "📄 Create File")
        menu.add_row("3", "📖 Read File")
        menu.add_row("4", "✏️  Write to File")
        menu.add_row("5", "🗑  Delete")
        menu.add_row("6", "🔁 Rename")
        menu.add_row("7", "🔒 Lock File")
        menu.add_row("8", "🔓 Unlock File")
        menu.add_row("9", "📂 Change Directory")
        menu.add_row("i", "ℹ️  File Info")
        menu.add_row("s", "💾 Save FS")
        menu.add_row("r", "🔄 Refresh")
        menu.add_row("0", "🚪 Exit")
        
        self.console.print("\n")
        self.console.print(Panel(menu, title="[bold]Menu[/bold]", border_style="green"))
    
    def _create_storage_panel(self, stats):
        pct = stats['utilization']
        bar_width = 40
        filled = int(bar_width * pct / 100)
        bar = '█' * filled + '░' * (bar_width - filled)
        color = "green" if pct < 50 else "yellow" if pct < 80 else "red"
        
        text = f"""
[cyan]Storage:[/cyan]  [{color}]{bar}[/{color}]  {pct:.1f}%

  Total: {self._fmt_size(stats['total_storage'])}  •  Used: {self._fmt_size(stats['used_storage'])}  •  Free: {self._fmt_size(stats['free_storage'])}
  Files: {stats['file_count']}  •  Blocks: {stats['used_blocks']}/{stats['total_blocks']}  •  Frag: {stats['fragmentation']:.0%}
"""
        return Panel(text.strip(), title="[bold]Storage Status[/bold]", border_style="blue")
    
    def _fmt_size(self, size):
        if size < 1024:
            return f"{size} B"
        elif size < 1024 * 1024:
            return f"{size / 1024:.1f} KB"
        return f"{size / (1024 * 1024):.1f} MB"
    
    def handle_choice(self, choice):
        actions = {
            '1': self.create_folder,
            '2': self.create_file,
            '3': self.read_file,
            '4': self.write_file,
            '5': self.delete_item,
            '6': self.rename_item,
            '7': self.lock_file,
            '8': self.unlock_file,
            '9': self.change_dir,
            'i': self.file_info,
            's': self.save_fs,
            'r': lambda: None,
            '0': self.exit_app
        }
        
        action = actions.get(choice.lower())
        if action:
            action()
        else:
            self.console.print(f"[red]Invalid option: {choice}[/red]")
            time.sleep(1)
    
    def create_folder(self):
        self.console.print("\n[bold cyan]📁 Create Folder[/bold cyan]")
        name = Prompt.ask("Folder name")
        try:
            self.fs.create_directory(name)
            self.console.print(f"[green]✅ Created folder: {name}[/green]")
        except FileSystemError as e:
            self.console.print(f"[red]❌ {e}[/red]")
        Prompt.ask("\nPress Enter to continue")
    
    def create_file(self):
        self.console.print("\n[bold cyan]📄 Create File[/bold cyan]")
        name = Prompt.ask("Filename")
        size = Prompt.ask("Initial size (bytes)", default="0")
        try:
            self.fs.create_file(name, int(size))
            self.console.print(f"[green]✅ Created: {name}[/green]")
        except (FileSystemError, ValueError) as e:
            self.console.print(f"[red]❌ {e}[/red]")
        Prompt.ask("\nPress Enter to continue")
    
    def read_file(self):
        self.console.print("\n[bold cyan]📖 Read File[/bold cyan]")
        name = Prompt.ask("Filename")
        try:
            content = self.fs.read_file_as_text(name)
            self.console.print(Panel(content if content else "(empty)", title=f"[bold]{name}[/bold]", border_style="green"))
        except FileSystemError as e:
            self.console.print(f"[red]❌ {e}[/red]")
        Prompt.ask("\nPress Enter to continue")
    
    def write_file(self):
        self.console.print("\n[bold cyan]✏️  Write File[/bold cyan]")
        name = Prompt.ask("Filename")
        content = Prompt.ask("Content")
        mode = Prompt.ask("Mode (overwrite/append)", default="overwrite")
        try:
            self.fs.write_file(name, content.encode('utf-8'), append=(mode == "append"))
            self.console.print(f"[green]✅ Written to: {name}[/green]")
        except FileSystemError as e:
            self.console.print(f"[red]❌ {e}[/red]")
        Prompt.ask("\nPress Enter to continue")
    
    def delete_item(self):
        self.console.print("\n[bold red]🗑  Delete[/bold red]")
        name = Prompt.ask("Name")
        if Confirm.ask(f"Delete '{name}'?", default=False):
            try:
                self.fs.delete_file(name)
                self.console.print(f"[green]✅ Deleted: {name}[/green]")
            except FileSystemError as e:
                self.console.print(f"[red]❌ {e}[/red]")
        Prompt.ask("\nPress Enter to continue")
    
    def rename_item(self):
        self.console.print("\n[bold cyan]🔁 Rename[/bold cyan]")
        old = Prompt.ask("Current name")
        new = Prompt.ask("New name")
        try:
            self.fs.rename_file(old, new)
            self.console.print(f"[green]✅ Renamed: {old} → {new}[/green]")
        except FileSystemError as e:
            self.console.print(f"[red]❌ {e}[/red]")
        Prompt.ask("\nPress Enter to continue")
    
    def lock_file(self):
        self.console.print("\n[bold yellow]🔒 Lock File[/bold yellow]")
        name = Prompt.ask("Filename")
        user = Prompt.ask("Lock as user", default="system")
        try:
            self.fs.lock_file(name, user)
            self.console.print(f"[green]✅ Locked: {name} by {user}[/green]")
        except FileSystemError as e:
            self.console.print(f"[red]❌ {e}[/red]")
        Prompt.ask("\nPress Enter to continue")
    
    def unlock_file(self):
        self.console.print("\n[bold yellow]🔓 Unlock File[/bold yellow]")
        name = Prompt.ask("Filename")
        try:
            self.fs.unlock_file(name)
            self.console.print(f"[green]✅ Unlocked: {name}[/green]")
        except FileSystemError as e:
            self.console.print(f"[red]❌ {e}[/red]")
        Prompt.ask("\nPress Enter to continue")
    
    def change_dir(self):
        self.console.print("\n[bold cyan]📂 Change Directory[/bold cyan]")
        path = Prompt.ask("Path (use .. for parent, / for root)")
        try:
            self.fs.change_directory(path)
            self.console.print(f"[green]✅ Changed to: {self.fs.get_current_directory()}[/green]")
        except FileSystemError as e:
            self.console.print(f"[red]❌ {e}[/red]")
        Prompt.ask("\nPress Enter to continue")
    
    def file_info(self):
        self.console.print("\n[bold cyan]ℹ️  Info[/bold cyan]")
        name = Prompt.ask("Name")
        try:
            info = self.fs.get_file_info(name)
            table = Table.grid(padding=(0, 2))
            table.add_column(style="cyan")
            table.add_column(style="white")
            table.add_row("Name:", info['filename'])
            table.add_row("Size:", f"{self._fmt_size(info['size'])}")
            table.add_row("Locked:", "Yes" if info.get('locked') else "No")
            self.console.print(Panel(table, title=f"[bold]{name}[/bold]", border_style="blue"))
        except FileSystemError as e:
            self.console.print(f"[red]❌ {e}[/red]")
        Prompt.ask("\nPress Enter to continue")
    
    def save_fs(self):
        try:
            self.fs.save_to_disk()
            self.console.print("\n[green]✅ Saved[/green]")
        except Exception as e:
            self.console.print(f"\n[red]❌ {e}[/red]")
        Prompt.ask("\nPress Enter to continue")
    
    def exit_app(self):
        self.running = False
    
    def shutdown(self):
        self.console.print("\n[cyan]Shutting down...[/cyan]")
        if Confirm.ask("💾 Save?", default=True):
            try:
                self.fs.save_to_disk()
                self.console.print("[green]✅ Saved[/green]")
            except Exception as e:
                self.console.print(f"[red]❌ {e}[/red]")
        self.console.print("\n[bold cyan]Goodbye! 👋[/bold cyan]\n")


def main():
    tui = SimpleFS_TUI()
    tui.run()


if __name__ == "__main__":
    main()
