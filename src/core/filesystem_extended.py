"""
Extended FileSystem with directory and locking support.
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

import pickle
import math
from src.core.inode_table import InodeTable
from src.core.block_storage import BlockStorage
from src.core.fat import FAT
from src.core.directory import Directory
from src.exceptions import *
from src.utils import setup_logging
from config.settings import *


class FileSystem:
    """Extended FileSystem with directories and file locking."""
    
    def __init__(self):
        self.logger = setup_logging()
        self.inode_table = InodeTable()
        self.block_storage = BlockStorage(NUM_BLOCKS, BLOCK_SIZE)
        self.fat = FAT(NUM_BLOCKS)
        self.directory = Directory()
        
        # Create root directory
        root = self.inode_table.create_inode("/", 0, "rwd", is_directory=True)
        self.root_inode_id = root.inode_id
        self.current_dir = "/"
        self.current_dir_inode = root.inode_id
        
        self.logger.info("File system initialized with directory support")
    
    def _get_current_inode(self):
        """Safely get current directory inode."""
        try:
            return self.inode_table.get_inode(self.current_dir_inode)
        except FileNotFoundError:
            # Reset to root if current directory is invalid
            self.current_dir = "/"
            self.current_dir_inode = self.root_inode_id
            return self.inode_table.get_inode(self.root_inode_id)
    
    def create_directory(self, name: str):
        """Create a new directory in current directory."""
        if not self.directory.validate_filename(name):
            raise InvalidFilenameError(f"Invalid directory name: {name}")
        
        current = self._get_current_inode()
        
        if current.get_child(name):
            raise FileAlreadyExistsError(f"Directory already exists: {name}")
        
        new_dir = self.inode_table.create_inode(name, 0, "rwd", is_directory=True)
        current.add_child(name, new_dir.inode_id)
        
        self.logger.info(f"Created directory: {name}")
        return True
    
    def create_file(self, filename: str, initial_size: int = 0):
        """Create file in current directory."""
        if not self.directory.validate_filename(filename):
            raise InvalidFilenameError(f"Invalid filename: {filename}")
        
        if initial_size > MAX_FILE_SIZE:
            raise FileSizeLimitExceededError(f"File size {initial_size} exceeds limit {MAX_FILE_SIZE}")
        
        current = self._get_current_inode()
        
        if current.get_child(filename):
            raise FileAlreadyExistsError(f"File already exists: {filename}")
        
        num_blocks = math.ceil(initial_size / BLOCK_SIZE) if initial_size > 0 else 0
        
        if num_blocks > self.block_storage.get_free_block_count():
            raise DiskFullError("Insufficient space")
        
        try:
            inode = self.inode_table.create_inode(filename, initial_size, "rwd", is_directory=False)
            
            if num_blocks > 0:
                blocks = self.fat.allocate_blocks(num_blocks)
                for block_id in blocks:
                    inode.add_block(block_id)
                    self.block_storage.allocate_block(block_id)
            
            current.add_child(filename, inode.inode_id)
            
            self.logger.info(f"Created file: {filename} ({initial_size} bytes)")
            return inode
            
        except Exception as e:
            self.logger.error(f"Failed to create file: {e}")
            raise
    
    def read_file(self, filename: str) -> bytes:
        """Read file from current directory."""
        current = self._get_current_inode()
        inode_id = current.get_child(filename)
        
        if not inode_id:
            raise FileNotFoundError(f"File not found: {filename}")
        
        inode = self.inode_table.get_inode(inode_id)
        
        if inode.is_directory:
            raise InvalidOperationError(f"Cannot read directory: {filename}")
        
        if not inode.has_permission('r'):
            raise PermissionDeniedError(f"No read permission: {filename}")
        
        if inode.is_locked:
            self.logger.warning(f"Reading locked file: {filename}")
        
        data = bytearray()
        for block_id in inode.blocks:
            block = self.block_storage.get_block(block_id)
            data.extend(block.data)
        
        data = data[:inode.size]
        inode.update_accessed_time()
        return bytes(data)
    
    def read_file_as_text(self, filename: str, encoding: str = 'utf-8') -> str:
        """Read file as text."""
        data = self.read_file(filename)
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            return data.decode(encoding, errors='replace')
    
    def write_file(self, filename: str, data: bytes, append: bool = False):
        """Write to file in current directory."""
        current = self._get_current_inode()
        inode_id = current.get_child(filename)
        
        if not inode_id:
            raise FileNotFoundError(f"File not found: {filename}")
        
        inode = self.inode_table.get_inode(inode_id)
        
        if inode.is_directory:
            raise InvalidOperationError(f"Cannot write to directory: {filename}")
        
        if inode.is_locked:
            raise PermissionDeniedError(f"File is locked: {filename}")
        
        if not inode.has_permission('w'):
            raise PermissionDeniedError(f"No write permission: {filename}")
        
        if append:
            new_size = inode.size + len(data)
        else:
            new_size = len(data)
        
        if new_size > MAX_FILE_SIZE:
            raise FileSizeLimitExceededError(f"File would exceed {MAX_FILE_SIZE} bytes")
        
        blocks_needed = math.ceil(new_size / BLOCK_SIZE)
        current_blocks = len(inode.blocks)
        
        if blocks_needed > current_blocks:
            additional = blocks_needed - current_blocks
            if additional > self.block_storage.get_free_block_count():
                raise DiskFullError("Insufficient space")
            
            new_blocks = self.fat.allocate_blocks(additional)
            for block_id in new_blocks:
                inode.add_block(block_id)
                self.block_storage.allocate_block(block_id)
        
        if append:
            existing = self.read_file(filename)
            full_data = existing + data
        else:
            full_data = data
        
        offset = 0
        for block_id in inode.blocks:
            chunk = full_data[offset:offset + BLOCK_SIZE]
            block = self.block_storage.get_block(block_id)
            block.write(chunk)
            offset += BLOCK_SIZE
            if offset >= len(full_data):
                break
        
        inode.size = new_size
        inode.update_modified_time()
        
        self.logger.info(f"Wrote {len(data)} bytes to {filename}")
        return True
    
    def delete_file(self, filename: str):
        """Delete file/directory from current directory."""
        current = self._get_current_inode()
        inode_id = current.get_child(filename)
        
        if not inode_id:
            raise FileNotFoundError(f"Not found: {filename}")
        
        inode = self.inode_table.get_inode(inode_id)
        
        if inode.is_locked:
            raise PermissionDeniedError(f"File is locked: {filename}")
        
        if not inode.has_permission('d'):
            raise PermissionDeniedError(f"No delete permission: {filename}")
        
        for block_id in inode.blocks:
            self.fat.deallocate_blocks([block_id])
            block = self.block_storage.get_block(block_id)
            block.clear()
            self.block_storage.deallocate_block(block_id)
        
        current.remove_child(filename)
        self.inode_table.delete_inode(inode_id)
        
        self.logger.info(f"Deleted: {filename}")
        return True
    
    def rename_file(self, old_name: str, new_name: str):
        """Rename file in current directory."""
        if not self.directory.validate_filename(new_name):
            raise InvalidFilenameError(f"Invalid name: {new_name}")
        
        current = self._get_current_inode()
        
        if not current.get_child(old_name):
            raise FileNotFoundError(f"Not found: {old_name}")
        
        if current.get_child(new_name):
            raise FileAlreadyExistsError(f"Already exists: {new_name}")
        
        inode_id = current.get_child(old_name)
        current.remove_child(old_name)
        current.add_child(new_name, inode_id)
        
        inode = self.inode_table.get_inode(inode_id)
        inode.name = new_name
        
        return True
    
    def lock_file(self, filename: str, user: str = "system"):
        """Lock a file."""
        current = self._get_current_inode()
        inode_id = current.get_child(filename)
        
        if not inode_id:
            raise FileNotFoundError(f"File not found: {filename}")
        
        inode = self.inode_table.get_inode(inode_id)
        
        if inode.is_directory:
            raise InvalidOperationError("Cannot lock directories")
        
        if inode.is_locked:
            raise InvalidOperationError(f"Already locked by {inode.locked_by}")
        
        inode.lock(user)
        self.logger.info(f"Locked: {filename} by {user}")
        return True
    
    def unlock_file(self, filename: str):
        """Unlock a file."""
        current = self._get_current_inode()
        inode_id = current.get_child(filename)
        
        if not inode_id:
            raise FileNotFoundError(f"File not found: {filename}")
        
        inode = self.inode_table.get_inode(inode_id)
        
        if not inode.is_locked:
            raise InvalidOperationError("File is not locked")
        
        inode.unlock()
        self.logger.info(f"Unlocked: {filename}")
        return True
    
    def change_directory(self, name: str):
        """Change to subdirectory or .. for parent."""
        if name == "..":
            self.current_dir = "/"
            self.current_dir_inode = self.root_inode_id
            return True
        
        if name == "/" or name == "~":
            self.current_dir = "/"
            self.current_dir_inode = self.root_inode_id
            return True
        
        current = self._get_current_inode()
        child_id = current.get_child(name)
        
        if not child_id:
            raise FileNotFoundError(f"Directory not found: {name}")
        
        child = self.inode_table.get_inode(child_id)
        
        if not child.is_directory:
            raise InvalidOperationError(f"Not a directory: {name}")
        
        self.current_dir = f"{self.current_dir}{name}/" if self.current_dir != "/" else f"/{name}/"
        self.current_dir_inode = child_id
        return True
    
    def list_directory(self):
        """List current directory contents."""
        current = self._get_current_inode()
        
        items = []
        for name in current.list_children():
            child_id = current.get_child(name)
            try:
                child = self.inode_table.get_inode(child_id)
                items.append({
                    'name': name,
                    'type': 'dir' if child.is_directory else 'file',
                    'size': child.size,
                    'locked': child.is_locked,
                    'inode_id': child_id,
                    'modified': child.modified_time
                })
            except FileNotFoundError:
                continue
        
        return items
    
    def get_current_directory(self):
        """Get current directory path."""
        return self.current_dir
    
    def get_file_info(self, filename: str):
        """Get file info."""
        current = self._get_current_inode()
        inode_id = current.get_child(filename)
        
        if not inode_id:
            raise FileNotFoundError(f"Not found: {filename}")
        
        inode = self.inode_table.get_inode(inode_id)
        
        return {
            'filename': filename,
            'size': inode.size,
            'blocks': len(inode.blocks),
            'inode_id': inode.inode_id,
            'permissions': inode.permissions,
            'locked': inode.is_locked,
            'locked_by': inode.locked_by,
            'created': inode.created_time,
            'modified': inode.modified_time,
            'accessed': inode.accessed_time
        }
    
    def list_files(self):
        """List all files (for compatibility)."""
        return self.list_directory()
    
    def file_exists(self, filename: str) -> bool:
        """Check if file exists."""
        current = self._get_current_inode()
        return current.get_child(filename) is not None
    
    def get_storage_stats(self):
        """Get storage statistics."""
        total = NUM_BLOCKS * BLOCK_SIZE
        free_blocks = self.block_storage.get_free_block_count()
        used_blocks = NUM_BLOCKS - free_blocks
        used = used_blocks * BLOCK_SIZE
        free = free_blocks * BLOCK_SIZE
        
        all_inodes = self.inode_table.get_all_inodes()
        file_count = sum(1 for i in all_inodes.values() if not i.is_directory)
        
        frag = self.fat.get_fragmentation_ratio()
        
        return {
            'total_storage': total,
            'used_storage': used,
            'free_storage': free,
            'utilization': (used / total * 100) if total > 0 else 0,
            'total_blocks': NUM_BLOCKS,
            'used_blocks': used_blocks,
            'free_blocks': free_blocks,
            'file_count': file_count,
            'fragmentation': frag
        }
    
    def save_to_disk(self, filepath: str = PERSISTENCE_FILE):
        """Save filesystem."""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        state = {
            'inode_table': self.inode_table.to_dict(),
            'block_storage': self.block_storage.to_dict(),
            'fat': self.fat.to_dict(),
            'root_inode_id': self.root_inode_id,
            'current_dir': self.current_dir,
            'current_dir_inode': self.current_dir_inode
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(state, f)
        
        self.logger.info(f"Saved to {filepath}")
    
    def load_from_disk(self, filepath: str = PERSISTENCE_FILE):
        """Load filesystem."""
        with open(filepath, 'rb') as f:
            state = pickle.load(f)
        
        self.inode_table = InodeTable.from_dict(state['inode_table'])
        self.block_storage = BlockStorage.from_dict(state['block_storage'])
        self.fat = FAT.from_dict(state['fat'])
        self.root_inode_id = state.get('root_inode_id', 0)
        self.current_dir = state.get('current_dir', '/')
        self.current_dir_inode = state.get('current_dir_inode', 0)
        
        self.logger.info(f"Loaded from {filepath}")
    
    def format_filesystem(self):
        """Format filesystem."""
        self.__init__()
        self.logger.info("Filesystem formatted")
