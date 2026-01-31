"""
GUI for SimpleFS with folder and locking support.
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, simpledialog
from datetime import datetime

from src.core.filesystem_extended import FileSystem
from src.exceptions import FileSystemError


class ModernButton(tk.Button):
    """Custom modern-styled button."""
    
    def __init__(self, parent, text, command, color="#4CAF50", **kwargs):
        super().__init__(
            parent,
            text=text,
            command=command,
            bg=color,
            fg="white",
            font=("Arial", 10, "bold"),
            relief=tk.FLAT,
            cursor="hand2",
            padx=20,
            pady=10,
            **kwargs
        )
        
        self.bind("<Enter>", lambda e: self.config(bg=self._lighten(color)))
        self.bind("<Leave>", lambda e: self.config(bg=color))
        self.default_color = color
        
    def _lighten(self, color):
        return color


class FileSystemGUI:
    """GUI for SimpleFS with folders and locking."""
    
    COLORS = {
        'primary': '#2196F3',
        'success': '#4CAF50',
        'danger': '#f44336',
        'warning': '#FF9800',
        'info': '#00BCD4',
        'dark': '#263238',
        'light': '#ECEFF1',
        'white': '#FFFFFF',
        'text': '#212121'
    }
    
    def __init__(self, root):
        self.root = root
        self.fs = FileSystem()
        self.selected_item = None
        
        self.root.title("SimpleFS File System Manager v2.0")
        self.root.geometry("1200x700")
        self.root.minsize(1000, 600)
        
        if os.path.exists("data/filesystem.dat"):
            try:
                self.fs.load_from_disk()
            except Exception:
                pass
        
        self.create_menu_bar()
        self.create_main_layout()
        
        self.refresh_file_list()
        self.update_storage_stats()
        
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def create_menu_bar(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New Folder", command=self.create_folder)
        file_menu.add_command(label="New File", command=self.create_file_dialog)
        file_menu.add_separator()
        file_menu.add_command(label="Save", command=self.save_filesystem)
        file_menu.add_command(label="Exit", command=self.on_closing)
        
        # Edit menu
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Edit", menu=edit_menu)
        edit_menu.add_command(label="Delete", command=self.delete_item)
        edit_menu.add_command(label="Rename", command=self.rename_item)
        
        # Lock menu
        lock_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Lock", menu=lock_menu)
        lock_menu.add_command(label="Lock File", command=self.lock_file)
        lock_menu.add_command(label="Unlock File", command=self.unlock_file)
        
        # View menu
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="View", menu=view_menu)
        view_menu.add_command(label="Refresh", command=self.refresh_file_list)
        view_menu.add_command(label="Storage Status", command=self.show_storage_status)
    
    def create_main_layout(self):
        main_container = tk.Frame(self.root, bg=self.COLORS['light'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.create_title_bar(main_container)
        
        # Current directory display
        dir_frame = tk.Frame(main_container, bg=self.COLORS['white'], relief=tk.RAISED, bd=1)
        dir_frame.pack(fill=tk.X, pady=(5, 10))
        
        tk.Label(dir_frame, text="📂 Current Directory:", bg=self.COLORS['white'], 
                font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=10, pady=5)
        
        self.dir_label = tk.Label(dir_frame, text="/", bg=self.COLORS['white'], 
                                 font=("Arial", 10), fg=self.COLORS['primary'])
        self.dir_label.pack(side=tk.LEFT, padx=5, pady=5)
        
        ModernButton(dir_frame, "⬆️ Parent", self.go_parent, self.COLORS['info']).pack(side=tk.RIGHT, padx=5, pady=5)
        ModernButton(dir_frame, "🏠 Root", self.go_root, self.COLORS['primary']).pack(side=tk.RIGHT, padx=5, pady=5)
        
        # Content area
        content_frame = tk.Frame(main_container, bg=self.COLORS['light'])
        content_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        self.create_file_browser(content_frame)
        self.create_operations_panel(content_frame)
        
        self.create_storage_panel(main_container)
        self.create_status_bar(main_container)
    
    def create_title_bar(self, parent):
        title_frame = tk.Frame(parent, bg=self.COLORS['primary'], height=60)
        title_frame.pack(fill=tk.X, pady=(0, 10))
        title_frame.pack_propagate(False)
        
        tk.Label(
            title_frame,
            text="📁 SimpleFS File System Manager v2.0",
            font=("Arial", 20, "bold"),
            bg=self.COLORS['primary'],
            fg=self.COLORS['white']
        ).pack(side=tk.LEFT, padx=20, pady=10)
        
        tk.Label(
            title_frame,
            text="With Folders & Locking",
            font=("Arial", 10),
            bg=self.COLORS['primary'],
            fg=self.COLORS['white']
        ).pack(side=tk.RIGHT, padx=20)
    
    def create_file_browser(self, parent):
        browser_frame = tk.Frame(parent, bg=self.COLORS['white'], relief=tk.RAISED, bd=2)
        browser_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        header = tk.Label(
            browser_frame,
            text="Directory Contents",
            font=("Arial", 12, "bold"),
            bg=self.COLORS['white'],
            fg=self.COLORS['text']
        )
        header.pack(pady=10)
        
        # Treeview
        tree_frame = tk.Frame(browser_frame, bg=self.COLORS['white'])
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        tree_scroll_y = ttk.Scrollbar(tree_frame)
        tree_scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.file_tree = ttk.Treeview(
            tree_frame,
            columns=("Type", "Size", "Locked", "Modified"),
            show="tree headings",
            yscrollcommand=tree_scroll_y.set,
            selectmode="browse"
        )
        
        tree_scroll_y.config(command=self.file_tree.yview)
        
        self.file_tree.heading("#0", text="Name", anchor=tk.W)
        self.file_tree.heading("Type", text="Type", anchor=tk.W)
        self.file_tree.heading("Size", text="Size", anchor=tk.E)
        self.file_tree.heading("Locked", text="Locked", anchor=tk.CENTER)
        self.file_tree.heading("Modified", text="Modified", anchor=tk.W)
        
        self.file_tree.column("#0", width=250, minwidth=150)
        self.file_tree.column("Type", width=80, minwidth=60)
        self.file_tree.column("Size", width=100, minwidth=80)
        self.file_tree.column("Locked", width=80, minwidth=60)
        self.file_tree.column("Modified", width=150, minwidth=120)
        
        self.file_tree.pack(fill=tk.BOTH, expand=True)
        
        self.file_tree.bind('<<TreeviewSelect>>', self.on_file_select)
        self.file_tree.bind('<Double-1>', self.on_file_double_click)
        
        self.create_context_menu()
    
    def create_context_menu(self):
        self.context_menu = tk.Menu(self.file_tree, tearoff=0)
        self.context_menu.add_command(label="Open/Read", command=self.on_file_double_click)
        self.context_menu.add_command(label="Edit", command=self.write_file_dialog)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="Rename", command=self.rename_item)
        self.context_menu.add_command(label="Delete", command=self.delete_item)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="Lock", command=self.lock_file)
        self.context_menu.add_command(label="Unlock", command=self.unlock_file)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="Properties", command=self.show_properties)
        
        self.file_tree.bind("<Button-3>", self.show_context_menu)
    
    def show_context_menu(self, event):
        item = self.file_tree.identify_row(event.y)
        if item:
            self.file_tree.selection_set(item)
            self.context_menu.post(event.x_root, event.y_root)
    
    def create_operations_panel(self, parent):
        ops_frame = tk.Frame(parent, bg=self.COLORS['white'], relief=tk.RAISED, bd=2)
        ops_frame.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(5, 0))
        ops_frame.config(width=350)
        ops_frame.pack_propagate(False)
        
        header = tk.Label(
            ops_frame,
            text="Operations",
            font=("Arial", 12, "bold"),
            bg=self.COLORS['white'],
            fg=self.COLORS['text']
        )
        header.pack(pady=10)
        
        btn_frame = tk.Frame(ops_frame, bg=self.COLORS['white'])
        btn_frame.pack(fill=tk.X, padx=20, pady=10)
        
        ModernButton(btn_frame, "📁 New Folder", self.create_folder, self.COLORS['primary']).pack(fill=tk.X, pady=5)
        ModernButton(btn_frame, "📄 New File", self.create_file_dialog, self.COLORS['success']).pack(fill=tk.X, pady=5)
        ModernButton(btn_frame, "📖 Read File", self.read_file, self.COLORS['info']).pack(fill=tk.X, pady=5)
        ModernButton(btn_frame, "✏️ Write", self.write_file_dialog, self.COLORS['info']).pack(fill=tk.X, pady=5)
        ModernButton(btn_frame, "🗑️ Delete", self.delete_item, self.COLORS['danger']).pack(fill=tk.X, pady=5)
        ModernButton(btn_frame, "🔁 Rename", self.rename_item, self.COLORS['warning']).pack(fill=tk.X, pady=5)
        
        ttk.Separator(ops_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=20, pady=20)
        
        tk.Label(ops_frame, text="Locking", font=("Arial", 11, "bold"), 
                bg=self.COLORS['white']).pack(pady=(0, 10))
        
        lock_frame = tk.Frame(ops_frame, bg=self.COLORS['white'])
        lock_frame.pack(fill=tk.X, padx=20, pady=10)
        
        ModernButton(lock_frame, "🔒 Lock", self.lock_file, self.COLORS['warning']).pack(fill=tk.X, pady=5)
        ModernButton(lock_frame, "🔓 Unlock", self.unlock_file, self.COLORS['success']).pack(fill=tk.X, pady=5)
        
        ttk.Separator(ops_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=20, pady=20)
        
        tk.Label(ops_frame, text="Item Info", font=("Arial", 11, "bold"),
                bg=self.COLORS['white']).pack(pady=(0, 10))
        
        self.info_text = scrolledtext.ScrolledText(
            ops_frame,
            height=10,
            width=40,
            font=("Courier", 9),
            bg=self.COLORS['light'],
            fg=self.COLORS['text'],
            relief=tk.FLAT
        )
        self.info_text.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 10))
        self.info_text.config(state=tk.DISABLED)
        
        sys_btn_frame = tk.Frame(ops_frame, bg=self.COLORS['white'])
        sys_btn_frame.pack(fill=tk.X, padx=20, pady=10)
        
        ModernButton(sys_btn_frame, "💾 Save", self.save_filesystem, 
                    self.COLORS['success']).pack(side=tk.LEFT, expand=True, padx=2)
        ModernButton(sys_btn_frame, "🔄 Refresh", self.refresh_file_list, 
                    self.COLORS['primary']).pack(side=tk.RIGHT, expand=True, padx=2)
    
    def create_storage_panel(self, parent):
        storage_frame = tk.Frame(parent, bg=self.COLORS['white'], relief=tk.RAISED, bd=2)
        storage_frame.pack(fill=tk.X, pady=(10, 0))
        
        tk.Label(
            storage_frame,
            text="Storage Status",
            font=("Arial", 11, "bold"),
            bg=self.COLORS['white'],
            fg=self.COLORS['text']
        ).pack(pady=(10, 5))
        
        info_frame = tk.Frame(storage_frame, bg=self.COLORS['white'])
        info_frame.pack(fill=tk.X, padx=20, pady=(0, 10))
        
        self.storage_var = tk.DoubleVar()
        self.storage_progress = ttk.Progressbar(
            info_frame,
            variable=self.storage_var,
            maximum=100,
            mode='determinate',
            length=400
        )
        self.storage_progress.pack(pady=5)
        
        label_frame = tk.Frame(info_frame, bg=self.COLORS['white'])
        label_frame.pack(fill=tk.X)
        
        self.storage_label = tk.Label(
            label_frame,
            text="",
            font=("Arial", 9),
            bg=self.COLORS['white'],
            fg=self.COLORS['text']
        )
        self.storage_label.pack(side=tk.LEFT)
        
        self.files_label = tk.Label(
            label_frame,
            text="",
            font=("Arial", 9),
            bg=self.COLORS['white'],
            fg=self.COLORS['text']
        )
        self.files_label.pack(side=tk.RIGHT)
    
    def create_status_bar(self, parent):
        self.status_bar = tk.Label(
            parent,
            text="Ready",
            font=("Arial", 9),
            bg=self.COLORS['dark'],
            fg=self.COLORS['white'],
            anchor=tk.W,
            relief=tk.SUNKEN
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X, pady=(10, 0))
    
    # ==================== FILE OPERATIONS ====================
    
    def refresh_file_list(self):
        for item in self.file_tree.get_children():
            self.file_tree.delete(item)
        
        try:
            self.dir_label.config(text=self.fs.get_current_directory())
            items = self.fs.list_directory()
            
            for item in sorted(items, key=lambda x: (x['type'] != 'dir', x['name'])):
                icon = "📁" if item['type'] == 'dir' else "📄"
                size = self._format_size(item['size']) if item['type'] == 'file' else ""
                locked = "🔒" if item.get('locked') else ""
                
                self.file_tree.insert(
                    '',
                    tk.END,
                    text=f"{icon} {item['name']}",
                    values=(item['type'], size, locked, item['modified'][:19]),
                    tags=(item['type'],)
                )
            
            self.update_status(f"Loaded {len(items)} items")
            
        except Exception as e:
            self.update_status(f"Error: {e}")
    
    def on_file_select(self, event):
        selection = self.file_tree.selection()
        if selection:
            item = self.file_tree.item(selection[0])
            name = item['text'].split(' ', 1)[1]  # Remove icon
            self.selected_item = name
            self.show_item_info(name)
    
    def on_file_double_click(self, event=None):
        if not self.selected_item:
            return
        
        try:
            items = self.fs.list_directory()
            item_info = next((i for i in items if i['name'] == self.selected_item), None)
            
            if item_info:
                if item_info['type'] == 'dir':
                    self.fs.change_directory(self.selected_item)
                    self.refresh_file_list()
                else:
                    self.read_file()
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def show_item_info(self, name):
        try:
            info = self.fs.get_file_info(name)
            
            text = f"Name:        {info['filename']}\n"
            text += f"Size:        {self._format_size(info['size'])} ({info['size']} bytes)\n"
            text += f"Blocks:      {info['blocks']}\n"
            text += f"Locked:      {'Yes by ' + info['locked_by'] if info['locked'] else 'No'}\n"
            text += f"Inode:       {info['inode_id']}\n"
            text += f"Permissions: {info['permissions']}\n"
            text += f"Created:     {info['created']}\n"
            text += f"Modified:    {info['modified']}\n"
            
            self.info_text.config(state=tk.NORMAL)
            self.info_text.delete(1.0, tk.END)
            self.info_text.insert(1.0, text)
            self.info_text.config(state=tk.DISABLED)
            
        except Exception as e:
            self.info_text.config(state=tk.NORMAL)
            self.info_text.delete(1.0, tk.END)
            self.info_text.insert(1.0, f"Error: {e}")
            self.info_text.config(state=tk.DISABLED)
    
    def create_folder(self):
        name = simpledialog.askstring("Create Folder", "Folder name:")
        if name:
            try:
                self.fs.create_directory(name)
                self.refresh_file_list()
                self.update_storage_stats()
                self.update_status(f"Created folder: {name}")
                messagebox.showinfo("Success", f"Folder '{name}' created!")
            except FileSystemError as e:
                messagebox.showerror("Error", str(e))
    
    def create_file_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Create New File")
        dialog.geometry("400x200")
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(dialog, text="Filename:", font=("Arial", 10)).pack(pady=(20, 5))
        name_entry = tk.Entry(dialog, font=("Arial", 10), width=40)
        name_entry.pack(pady=5)
        name_entry.focus()
        
        tk.Label(dialog, text="Initial Size (bytes):", font=("Arial", 10)).pack(pady=(10, 5))
        size_entry = tk.Entry(dialog, font=("Arial", 10), width=40)
        size_entry.insert(0, "0")
        size_entry.pack(pady=5)
        
        def create():
            try:
                self.fs.create_file(name_entry.get(), int(size_entry.get()))
                self.refresh_file_list()
                self.update_storage_stats()
                self.update_status(f"Created: {name_entry.get()}")
                messagebox.showinfo("Success", "File created!")
                dialog.destroy()
            except Exception as e:
                messagebox.showerror("Error", str(e))
        
        btn_frame = tk.Frame(dialog)
        btn_frame.pack(pady=20)
        
        ModernButton(btn_frame, "Create", create, self.COLORS['success']).pack(side=tk.LEFT, padx=5)
        ModernButton(btn_frame, "Cancel", dialog.destroy, self.COLORS['danger']).pack(side=tk.LEFT, padx=5)
    
    def read_file(self):
        if not self.selected_item:
            messagebox.showwarning("Warning", "Select a file first")
            return
        
        try:
            content = self.fs.read_file_as_text(self.selected_item)
            
            window = tk.Toplevel(self.root)
            window.title(f"Reading: {self.selected_item}")
            window.geometry("700x500")
            
            text = scrolledtext.ScrolledText(window, font=("Courier", 10), wrap=tk.WORD)
            text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            text.insert(1.0, content)
            text.config(state=tk.DISABLED)
            
            ModernButton(window, "Close", window.destroy, self.COLORS['primary']).pack(pady=10)
            
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def write_file_dialog(self):
        if not self.selected_item:
            messagebox.showwarning("Warning", "Select a file first")
            return
        
        window = tk.Toplevel(self.root)
        window.title(f"Write to: {self.selected_item}")
        window.geometry("700x500")
        
        tk.Label(window, text="Content:", font=("Arial", 10, "bold")).pack(pady=10)
        
        text = scrolledtext.ScrolledText(window, font=("Courier", 10), wrap=tk.WORD)
        text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        try:
            existing = self.fs.read_file_as_text(self.selected_item)
            text.insert(1.0, existing)
        except:
            pass
        
        append_var = tk.BooleanVar(value=False)
        tk.Checkbutton(window, text="Append", variable=append_var, font=("Arial", 9)).pack()
        
        def write():
            try:
                content = text.get(1.0, tk.END).strip()
                self.fs.write_file(self.selected_item, content.encode('utf-8'), append=append_var.get())
                self.refresh_file_list()
                self.update_storage_stats()
                self.update_status(f"Written to: {self.selected_item}")
                messagebox.showinfo("Success", "File written!")
                window.destroy()
            except Exception as e:
                messagebox.showerror("Error", str(e))
        
        btn_frame = tk.Frame(window)
        btn_frame.pack(pady=10)
        
        ModernButton(btn_frame, "Write", write, self.COLORS['success']).pack(side=tk.LEFT, padx=5)
        ModernButton(btn_frame, "Cancel", window.destroy, self.COLORS['danger']).pack(side=tk.LEFT, padx=5)
    
    def delete_item(self):
        if not self.selected_item:
            messagebox.showwarning("Warning", "Select an item first")
            return
        
        if messagebox.askyesno("Confirm", f"Delete '{self.selected_item}'?"):
            try:
                self.fs.delete_file(self.selected_item)
                self.refresh_file_list()
                self.update_storage_stats()
                self.update_status(f"Deleted: {self.selected_item}")
                self.selected_item = None
            except Exception as e:
                messagebox.showerror("Error", str(e))
    
    def rename_item(self):
        if not self.selected_item:
            messagebox.showwarning("Warning", "Select an item first")
            return
        
        new_name = simpledialog.askstring("Rename", "New name:", initialvalue=self.selected_item)
        
        if new_name and new_name != self.selected_item:
            try:
                self.fs.rename_file(self.selected_item, new_name)
                self.refresh_file_list()
                self.update_status(f"Renamed: {self.selected_item} → {new_name}")
                self.selected_item = new_name
            except Exception as e:
                messagebox.showerror("Error", str(e))
    
    def lock_file(self):
        if not self.selected_item:
            messagebox.showwarning("Warning", "Select a file first")
            return
        
        user = simpledialog.askstring("Lock File", "Lock as user:", initialvalue="system")
        if user:
            try:
                self.fs.lock_file(self.selected_item, user)
                self.refresh_file_list()
                self.show_item_info(self.selected_item)
                self.update_status(f"Locked: {self.selected_item} by {user}")
                messagebox.showinfo("Success", f"File locked by {user}")
            except Exception as e:
                messagebox.showerror("Error", str(e))
    
    def unlock_file(self):
        if not self.selected_item:
            messagebox.showwarning("Warning", "Select a file first")
            return
        
        try:
            self.fs.unlock_file(self.selected_item)
            self.refresh_file_list()
            self.show_item_info(self.selected_item)
            self.update_status(f"Unlocked: {self.selected_item}")
            messagebox.showinfo("Success", "File unlocked")
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def go_parent(self):
        try:
            self.fs.change_directory("..")
            self.refresh_file_list()
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def go_root(self):
        try:
            self.fs.change_directory("/")
            self.refresh_file_list()
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def show_properties(self):
        if not self.selected_item:
            messagebox.showwarning("Warning", "Select an item first")
            return
        
        try:
            info = self.fs.get_file_info(self.selected_item)
            
            window = tk.Toplevel(self.root)
            window.title(f"Properties: {self.selected_item}")
            window.geometry("450x400")
            
            fields = [
                ("Name", info['filename']),
                ("Size", f"{self._format_size(info['size'])} ({info['size']} bytes)"),
                ("Blocks", info['blocks']),
                ("Locked", f"Yes by {info['locked_by']}" if info['locked'] else "No"),
                ("Inode ID", info['inode_id']),
                ("Permissions", info['permissions']),
                ("Created", info['created']),
                ("Modified", info['modified']),
                ("Accessed", info['accessed'])
            ]
            
            for label, value in fields:
                frame = tk.Frame(window, bg=self.COLORS['white'])
                frame.pack(fill=tk.X, padx=20, pady=5)
                
                tk.Label(frame, text=f"{label}:", font=("Arial", 10, "bold"),
                        bg=self.COLORS['white'], width=15, anchor=tk.W).pack(side=tk.LEFT)
                
                tk.Label(frame, text=str(value), font=("Arial", 10),
                        bg=self.COLORS['white'], anchor=tk.W).pack(side=tk.LEFT, fill=tk.X, expand=True)
            
            ModernButton(window, "Close", window.destroy, self.COLORS['primary']).pack(pady=20)
            
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def save_filesystem(self):
        try:
            self.fs.save_to_disk()
            self.update_status("File system saved")
            messagebox.showinfo("Success", "Saved!")
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def update_storage_stats(self):
        try:
            stats = self.fs.get_storage_stats()
            
            util = stats['utilization']
            self.storage_var.set(util)
            
            used = self._format_size(stats['used_storage'])
            total = self._format_size(stats['total_storage'])
            free = self._format_size(stats['free_storage'])
            
            self.storage_label.config(
                text=f"Used: {used} / {total} ({util:.1f}%) | Free: {free}"
            )
            
            self.files_label.config(
                text=f"Files: {stats['file_count']} | Blocks: {stats['used_blocks']}/{stats['total_blocks']}"
            )
            
        except Exception as e:
            self.update_status(f"Error: {e}")
    
    def show_storage_status(self):
        try:
            stats = self.fs.get_storage_stats()
            
            msg = f"""
Total Storage:    {self._format_size(stats['total_storage'])}
Used Storage:     {self._format_size(stats['used_storage'])} ({stats['utilization']:.1f}%)
Free Storage:     {self._format_size(stats['free_storage'])}

Total Blocks:     {stats['total_blocks']}
Used Blocks:      {stats['used_blocks']}
Free Blocks:      {stats['free_blocks']}

Files:            {stats['file_count']}
Fragmentation:    {stats['fragmentation']:.1%}
"""
            messagebox.showinfo("Storage Status", msg)
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def update_status(self, msg):
        self.status_bar.config(text=f"  {msg}")
    
    def _format_size(self, size):
        if size < 1024:
            return f"{size} B"
        elif size < 1024 * 1024:
            return f"{size / 1024:.1f} KB"
        return f"{size / (1024 * 1024):.1f} MB"
    
    def on_closing(self):
        try:
            if messagebox.askyesno("Save?", "Save before exit?"):
                self.fs.save_to_disk()
        except:
            pass
        self.root.destroy()


def main():
    root = tk.Tk()
    app = FileSystemGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
