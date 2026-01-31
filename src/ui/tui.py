"""
Professional TUI for SimpleFS using Textual framework.
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from textual.app import App, ComposeResult
from textual.widgets import (
    Header, Footer, ListView, ListItem, Label,
    Input, Button, RichText, MarkdownViewer, Log,
    TabbedContent, TabPane, Static, Tree
)
from textual.containers import Container, Horizontal, Vertical, ScrollableContainer
from textual.screen import ModalScreen
from textual.reactive import reactive
from textual import on, work
from rich.text import Text
from rich.table import Table
from rich.panel import Panel
from rich import box
import time

from src.core.filesystem import FileSystem
from src.exceptions import (
    FileSystemError,
    FileNotFoundError as FSFileNotFound,
    FileAlreadyExistsError,
    DiskFullError,
    InvalidFilenameError,
    FileSizeLimitExceededError
)


# ─────────────────────────────────────────────
# MODAL SCREENS
# ─────────────────────────────────────────────

class CreateFileScreen(ModalScreen):
    """Modal for creating a new file."""

    CSS = """
    CreateFileScreen {
        align: center middle;
    }
    .modal-box {
        width: 50;
        height: auto;
        background: $surface;
        border: heavy $primary;
        padding: 2 3;
        border-title-align: left;
    }
    .modal-box Input {
        margin: 1 0;
    }
    .modal-box .btn-row {
        margin-top: 2;
        height: auto;
    }
    .modal-box Button {
        margin-right: 1;
    }
    """

    def compose(self) -> ComposeResult:
        with Container(classes="modal-box"):
            yield Label("📄 Create New File", classes="modal-title")
            yield Input(placeholder="Filename (e.g. notes.txt)", id="filename-input")
            yield Input(placeholder="Initial size in bytes (default 0)", id="size-input", value="0")
            with Horizontal(classes="btn-row"):
                yield Button("Create", variant="primary", id="btn-create")
                yield Button("Cancel", variant="default", id="btn-cancel")

    @on(Button.Pressed, "#btn-cancel")
    def cancel(self):
        self.dismiss(None)

    @on(Button.Pressed, "#btn-create")
    def do_create(self):
        filename = self.query_one("#filename-input", Input).value.strip()
        size_str = self.query_one("#size-input", Input).value.strip()
        try:
            size = int(size_str) if size_str else 0
        except ValueError:
            size = 0
        self.dismiss({"filename": filename, "size": size})


class WriteFileScreen(ModalScreen):
    """Modal for writing to a file."""

    CSS = """
    WriteFileScreen {
        align: center middle;
    }
    .modal-box {
        width: 70;
        height: 25;
        background: $surface;
        border: heavy $primary;
        padding: 2 3;
        border-title-align: left;
    }
    .modal-box Input {
        margin: 1 0;
    }
    .modal-box .btn-row {
        margin-top: 1;
        height: auto;
    }
    .modal-box Button {
        margin-right: 1;
    }
    .modal-box .text-area {
        height: 12;
        border: solid $accent;
    }
    """

    def __init__(self, filename: str, existing_content: str = ""):
        super().__init__()
        self.filename = filename
        self.existing_content = existing_content

    def compose(self) -> ComposeResult:
        with Container(classes="modal-box"):
            yield Label(f"✏️  Write to: {self.filename}")
            yield Input(placeholder="Content to write...", id="write-input", value=self.existing_content)
            yield Input(placeholder="append / overwrite (default: overwrite)", id="mode-input", value="overwrite")
            with Horizontal(classes="btn-row"):
                yield Button("Write", variant="primary", id="btn-write")
                yield Button("Cancel", variant="default", id="btn-cancel")

    @on(Button.Pressed, "#btn-cancel")
    def cancel(self):
        self.dismiss(None)

    @on(Button.Pressed, "#btn-write")
    def do_write(self):
        content = self.query_one("#write-input", Input).value
        mode = self.query_one("#mode-input", Input).value.strip().lower()
        append = mode == "append"
        self.dismiss({"content": content, "append": append})


class RenameFileScreen(ModalScreen):
    """Modal for renaming a file."""

    CSS = """
    RenameFileScreen {
        align: center middle;
    }
    .modal-box {
        width: 50;
        height: auto;
        background: $surface;
        border: heavy $primary;
        padding: 2 3;
    }
    .modal-box Input {
        margin: 1 0;
    }
    .modal-box .btn-row {
        margin-top: 2;
        height: auto;
    }
    .modal-box Button {
        margin-right: 1;
    }
    """

    def __init__(self, old_name: str):
        super().__init__()
        self.old_name = old_name

    def compose(self) -> ComposeResult:
        with Container(classes="modal-box"):
            yield Label(f"✏️  Rename: {self.old_name}")
            yield Input(placeholder="New filename", id="newname-input", value=self.old_name)
            with Horizontal(classes="btn-row"):
                yield Button("Rename", variant="primary", id="btn-rename")
                yield Button("Cancel", variant="default", id="btn-cancel")

    @on(Button.Pressed, "#btn-cancel")
    def cancel(self):
        self.dismiss(None)

    @on(Button.Pressed, "#btn-rename")
    def do_rename(self):
        new_name = self.query_one("#newname-input", Input).value.strip()
        self.dismiss({"new_name": new_name})


class ConfirmScreen(ModalScreen):
    """Generic confirmation modal."""

    CSS = """
    ConfirmScreen {
        align: center middle;
    }
    .modal-box {
        width: 50;
        height: auto;
        background: $surface;
        border: heavy $warning;
        padding: 2 3;
    }
    .modal-box .btn-row {
        margin-top: 2;
        height: auto;
    }
    .modal-box Button {
        margin-right: 1;
    }
    """

    def __init__(self, message: str):
        super().__init__()
        self.message = message

    def compose(self) -> ComposeResult:
        with Container(classes="modal-box"):
            yield Label(self.message)
            with Horizontal(classes="btn-row"):
                yield Button("Yes", variant="warning", id="btn-yes")
                yield Button("No", variant="default", id="btn-no")

    @on(Button.Pressed, "#btn-no")
    def cancel(self):
        self.dismiss(False)

    @on(Button.Pressed, "#btn-yes")
    def confirm(self):
        self.dismiss(True)


class ReadFileScreen(ModalScreen):
    """Modal for reading file content."""

    CSS = """
    ReadFileScreen {
        align: center middle;
    }
    .modal-box {
        width: 75;
        height: 22;
        background: $surface;
        border: heavy $success;
        padding: 1 2;
    }
    .content-area {
        height: 16;
        border: solid $accent;
        overflow-y: auto;
        padding: 1;
    }
    .btn-row {
        margin-top: 1;
        height: auto;
    }
    """

    def __init__(self, filename: str, content: str):
        super().__init__()
        self.filename = filename
        self.content = content

    def compose(self) -> ComposeResult:
        with Container(classes="modal-box"):
            yield Label(f"📖 Reading: {self.filename}")
            yield Static(self.content, classes="content-area")
            with Horizontal(classes="btn-row"):
                yield Button("Close", variant="default", id="btn-close")

    @on(Button.Pressed, "#btn-close")
    def close(self):
        self.dismiss(None)


# ─────────────────────────────────────────────
# MAIN APP
# ─────────────────────────────────────────────

class SimpleFS_App(App):
    """Professional TUI for SimpleFS File System using Textual."""

    TITLE = "SimpleFS File System"
    SUBTITLE = "v1.0"

    BINDINGS = [
        ("n", "create_file", "New File"),
        ("d", "delete_file", "Delete"),
        ("r", "read_file", "Read"),
        ("w", "write_file", "Write"),
        ("e", "rename_file", "Rename"),
        ("s", "save_fs", "Save"),
        ("q", "quit", "Quit"),
    ]

    CSS = """
    /* ── App root ── */
    SimpleFS_App {
        background: $surface;
    }

    /* ── Layout split ── */
    .app-layout {
        display: grid;
        grid-template-columns: 1fr 38;
        height: 100%;
    }

    /* ── Left: file list panel ── */
    .left-panel {
        border-right: solid $accent;
        display: flex;
        flex-direction: column;
    }
    .left-panel .panel-header {
        background: $primary;
        color: $text;
        padding: 0 1;
        height: 3;
        content-align: left middle;
    }
    .left-panel ListView {
        flex: 1;
    }
    .left-panel ListItem {
        padding: 0 1;
        height: 1;
    }
    .left-panel ListItem:hover {
        background: $accent 30%;
    }
    .left-panel ListItem.selected {
        background: $primary 40%;
    }
    .empty-label {
        color: $text-muted;
        content-align: center middle;
        height: 100%;
    }

    /* ── Right: info + actions panel ── */
    .right-panel {
        display: flex;
        flex-direction: column;
        padding: 1;
        overflow-y: auto;
    }
    .right-panel .section-title {
        color: $primary;
        text-style: bold;
        margin-bottom: 1;
        margin-top: 1;
    }
    .right-panel .info-box {
        background: $surface-darken-1;
        border: solid $accent;
        padding: 1;
        margin-bottom: 1;
        height: auto;
    }
    .right-panel .btn-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        grid-gutter: 1;
        margin-bottom: 1;
    }
    .right-panel Button {
        width: 100%;
    }
    .right-panel .storage-bar-bg {
        background: $surface-darken-2;
        height: 1;
        margin: 1 0;
    }
    .right-panel .storage-bar-fill {
        height: 1;
    }

    /* ── Status log at bottom ── */
    .status-bar {
        height: 1;
        background: $surface-darken-2;
        color: $text-muted;
        padding: 0 1;
        content-align: left middle;
    }
    """

    def __init__(self):
        super().__init__()
        self.fs = FileSystem()
        self.selected_file: str | None = None
        self.status_msg = "Ready"

        # Try loading existing filesystem
        if os.path.exists("data/filesystem.dat"):
            try:
                self.fs.load_from_disk()
            except Exception:
                pass

    # ── Compose UI tree ──
    def compose(self) -> ComposeResult:
        yield Header()
        with Container(classes="app-layout"):
            # Left panel
            with Container(classes="left-panel"):
                yield Static("  📁  Files", classes="panel-header")
                yield ListView(id="file-list")
            # Right panel
            with ScrollableContainer(classes="right-panel"):
                yield Static("Actions", classes="section-title")
                with Container(classes="btn-grid"):
                    yield Button("📄 New", variant="primary", id="btn-create")
                    yield Button("📖 Read", variant="default", id="btn-read")
                    yield Button("✏️  Write", variant="default", id="btn-write")
                    yield Button("🗑  Delete", variant="warning", id="btn-delete")
                    yield Button("🔁 Rename", variant="default", id="btn-rename")
                    yield Button("💾 Save", variant="success", id="btn-save")

                yield Static("File Info", classes="section-title")
                yield Static("Select a file to view details.", id="info-display", classes="info-box")

                yield Static("Storage", classes="section-title")
                yield Static("", id="storage-bar-bg", classes="storage-bar-bg")
                yield Static("", id="storage-label")
        yield Static(self.status_msg, id="status-bar", classes="status-bar")
        yield Footer()

    # ── On mount: populate list ──
    def on_mount(self):
        self.refresh_file_list()
        self.refresh_storage()
        self.log_status("Loaded. Use buttons or keybindings (press ? for help).")

    # ──────────────────────────────────────────
    # HELPERS
    # ──────────────────────────────────────────

    def log_status(self, msg: str):
        self.status_msg = msg
        try:
            self.query_one("#status-bar", Static).update(f"  {msg}")
        except Exception:
            pass

    def refresh_file_list(self):
        file_list = self.query_one("#file-list", ListView)
        file_list.clear()
        try:
            files = self.fs.list_files()
            if not files:
                file_list.append(ListItem(Label("  (empty — create a file)", classes="empty-label")))
            else:
                for f in sorted(files, key=lambda x: x["filename"]):
                    size = self._fmt_size(f["size"])
                    label_text = f"  📄  {f['filename']}   ({size})"
                    file_list.append(ListItem(Label(label_text), id=f"file-{f['filename']}"))
        except Exception as e:
            self.log_status(f"Error listing files: {e}")

    def refresh_storage(self):
        try:
            stats = self.fs.get_storage_stats()
            pct = stats["utilization"]
            used = self._fmt_size(stats["used_storage"])
            total = self._fmt_size(stats["total_storage"])
            free = self._fmt_size(stats["free_storage"])
            files = stats["file_count"]
            frag = stats["fragmentation"]

            # Update label
            self.query_one("#storage-label", Static).update(
                f"  Used: {used} / {total} ({pct:.1f}%)  •  Free: {free}  •  Files: {files}  •  Frag: {frag:.0%}"
            )
        except Exception:
            pass

    def refresh_info(self):
        if not self.selected_file:
            self.query_one("#info-display", Static).update("Select a file to view details.")
            return
        try:
            info = self.fs.get_file_info(self.selected_file)
            txt = (
                f"  Name:        {info['filename']}\n"
                f"  Size:        {self._fmt_size(info['size'])} ({info['size']} bytes)\n"
                f"  Blocks:      {info['blocks']}\n"
                f"  Inode:       {info['inode_id']}\n"
                f"  Permissions: {info['permissions']}\n"
                f"  Created:     {info['created']}\n"
                f"  Modified:    {info['modified']}\n"
                f"  Accessed:    {info['accessed']}"
            )
            self.query_one("#info-display", Static).update(txt)
        except Exception as e:
            self.query_one("#info-display", Static).update(f"  Error: {e}")

    def _fmt_size(self, size: int) -> str:
        if size < 1024:
            return f"{size} B"
        elif size < 1024 * 1024:
            return f"{size / 1024:.1f} KB"
        return f"{size / (1024 * 1024):.1f} MB"

    def _get_selected_filename(self) -> str | None:
        file_list = self.query_one("#file-list", ListView)
        if file_list.index is not None and file_list.children:
            item = file_list.children[file_list.index]
            item_id = item.id or ""
            if item_id.startswith("file-"):
                return item_id[len("file-"):]
        return None

    # ── ListView selection ──
    def on_list_view_selected(self, event: ListView.Selected):
        item = event.item
        item_id = item.id or ""
        if item_id.startswith("file-"):
            self.selected_file = item_id[len("file-"):]
            self.refresh_info()
        else:
            self.selected_file = None

    # ──────────────────────────────────────────
    # BUTTON HANDLERS
    # ──────────────────────────────────────────

    @on(Button.Pressed, "#btn-create")
    def on_btn_create(self):
        self.action_create_file()

    @on(Button.Pressed, "#btn-read")
    def on_btn_read(self):
        self.action_read_file()

    @on(Button.Pressed, "#btn-write")
    def on_btn_write(self):
        self.action_write_file()

    @on(Button.Pressed, "#btn-delete")
    def on_btn_delete(self):
        self.action_delete_file()

    @on(Button.Pressed, "#btn-rename")
    def on_btn_rename(self):
        self.action_rename_file()

    @on(Button.Pressed, "#btn-save")
    def on_btn_save(self):
        self.action_save_fs()

    # ──────────────────────────────────────────
    # ACTIONS (keybindings + buttons)
    # ──────────────────────────────────────────

    async def action_create_file(self):
        result = await self.app.install_screen(CreateFileScreen(), "create")
        result = await self.app.push_screen_wait(CreateFileScreen())
        if result:
            try:
                self.fs.create_file(result["filename"], result["size"])
                self.log_status(f"✅ Created: {result['filename']}")
                self.refresh_file_list()
                self.refresh_storage()
            except FileSystemError as e:
                self.log_status(f"❌ {e}")

    async def action_read_file(self):
        fname = self._get_selected_filename()
        if not fname:
            self.log_status("⚠️  Select a file first.")
            return
        try:
            content = self.fs.read_file_as_text(fname)
            if not content:
                content = "(empty file)"
            await self.app.push_screen_wait(ReadFileScreen(fname, content))
        except FileSystemError as e:
            self.log_status(f"❌ {e}")

    async def action_write_file(self):
        fname = self._get_selected_filename()
        if not fname:
            self.log_status("⚠️  Select a file first.")
            return
        try:
            existing = self.fs.read_file_as_text(fname)
        except Exception:
            existing = ""
        result = await self.app.push_screen_wait(WriteFileScreen(fname, existing))
        if result:
            try:
                self.fs.write_file(fname, result["content"].encode("utf-8"), append=result["append"])
                self.log_status(f"✅ Written to: {fname}")
                self.refresh_file_list()
                self.refresh_storage()
                self.refresh_info()
            except FileSystemError as e:
                self.log_status(f"❌ {e}")

    async def action_delete_file(self):
        fname = self._get_selected_filename()
        if not fname:
            self.log_status("⚠️  Select a file first.")
            return
        confirmed = await self.app.push_screen_wait(ConfirmScreen(f"🗑  Delete '{fname}'?"))
        if confirmed:
            try:
                self.fs.delete_file(fname)
                self.selected_file = None
                self.log_status(f"✅ Deleted: {fname}")
                self.refresh_file_list()
                self.refresh_storage()
                self.refresh_info()
            except FileSystemError as e:
                self.log_status(f"❌ {e}")

    async def action_rename_file(self):
        fname = self._get_selected_filename()
        if not fname:
            self.log_status("⚠️  Select a file first.")
            return
        result = await self.app.push_screen_wait(RenameFileScreen(fname))
        if result and result["new_name"] != fname:
            try:
                self.fs.rename_file(fname, result["new_name"])
                self.selected_file = result["new_name"]
                self.log_status(f"✅ Renamed: {fname} → {result['new_name']}")
                self.refresh_file_list()
                self.refresh_info()
            except FileSystemError as e:
                self.log_status(f"❌ {e}")

    def action_save_fs(self):
        try:
            self.fs.save_to_disk()
            self.log_status("✅ File system saved.")
        except Exception as e:
            self.log_status(f"❌ Save failed: {e}")


def main():
    app = SimpleFS_App()
    app.run()


if __name__ == "__main__":
    main()
