"""
Main FileSystem class - coordinates all file system operations.
"""
import sys
import os
sys.path.insert(0, '/home/youruser/Projects/file_system_project')

from typing import Optional, List, Dict
import math
from datetime import datetime

from config.settings import BLOCK_SIZE, NUM_BLOCKS, MAX_FILE_SIZE
from src.core.inode_table import InodeTable
from src.core.block_storage import BlockStorage
from src.core.fat import FAT
from src.core.directory import Directory
from src.core.inode import Inode
from src.exceptions import (
    FileNotFoundError,
    FileAlreadyExistsError,
    DiskFullError,
    FileSizeLimitExceededError,
    InvalidOperationError
)
from src.utils import setup_logging, get_timestamp


class FileSystem:
    """
    Main file system class that provides high-level file operations.
    
    Coordinates:
    - Directory (filename → inode mapping)
    - InodeTable (file metadata)
    - FAT (block allocation)
    - BlockStorage (actual data)
    
    Attributes:
        directory (Directory): File name management
        inode_table (InodeTable): File metadata management
        fat (FAT): Block allocation management
        block_storage (BlockStorage): Data storage
        logger: Logging instance
    """
    
    def __init__(self):
        """Initialize the file system with all components."""
        self.directory = Directory()
        self.inode_table = InodeTable()
        self.fat = FAT(NUM_BLOCKS)
        self.block_storage = BlockStorage(NUM_BLOCKS, BLOCK_SIZE)
        self.logger = setup_logging()
        self.logger.info("File system initialized")
    
    def _calculate_blocks_needed(self, size: int) -> int:
        """Calculate number of blocks needed for given size."""
        if size == 0:
            return 0
        return math.ceil(size / BLOCK_SIZE)
    
    def _validate_file_size(self, size: int) -> None:
        """Validate that file size is within limits."""
        if size > MAX_FILE_SIZE:
            raise FileSizeLimitExceededError(
                f"File size {size} exceeds maximum {MAX_FILE_SIZE}"
            )
    
    def create_file(self, filename: str, initial_size: int = 0) -> bool:
        """
        Create a new file in the file system.
        
        Args:
            filename: Name of the file to create
            initial_size: Initial size in bytes (default 0)
            
        Returns:
            True if successful
            
        Raises:
            FileAlreadyExistsError: If file already exists
            DiskFullError: If insufficient space
            FileSizeLimitExceededError: If size exceeds maximum
        """
        self.logger.info(f"Creating file: {filename}, size: {initial_size}")
        
        try:
            # Validate inputs
            self.directory.validate_filename(filename)
            self._validate_file_size(initial_size)
            
            if self.directory.file_exists(filename):
                raise FileAlreadyExistsError(f"File already exists: {filename}")
            
            # Calculate blocks needed
            blocks_needed = self._calculate_blocks_needed(initial_size)
            
            # Create inode
            inode = self.inode_table.create_inode(size=initial_size)
            
            # Allocate blocks if size > 0
            if blocks_needed > 0:
                try:
                    allocated_blocks = self.fat.allocate_blocks(blocks_needed)
                    
                    # Add blocks to inode
                    for block_id in allocated_blocks:
                        inode.add_block(block_id)
                        # Mark block as allocated in storage
                        block = self.block_storage.get_block(block_id)
                        block.allocate()
                    
                except DiskFullError as e:
                    # Rollback: remove inode if allocation failed
                    self.inode_table.delete_inode(inode.inode_id)
                    raise e
            
            # Add to directory
            self.directory.add_file(filename, inode.inode_id)
            
            self.logger.info(f"File created successfully: {filename}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to create file {filename}: {str(e)}")
            raise
    
    def get_file_info(self, filename: str) -> Dict:
        """
        Get detailed information about a file.
        
        Args:
            filename: Name of the file
            
        Returns:
            Dictionary with file information
        """
        if not self.directory.file_exists(filename):
            raise FileNotFoundError(f"File not found: {filename}")
        
        inode_id = self.directory.get_inode_id(filename)
        inode = self.inode_table.get_inode(inode_id)
        
        return {
            'filename': filename,
            'size': inode.size,
            'blocks': inode.get_num_blocks(),
            'created': inode.created_time.strftime("%Y-%m-%d %H:%M:%S"),
            'modified': inode.modified_time.strftime("%Y-%m-%d %H:%M:%S"),
            'accessed': inode.accessed_time.strftime("%Y-%m-%d %H:%M:%S"),
            'permissions': inode.permissions,
            'inode_id': inode.inode_id
        }
    
    def list_files(self) -> List[Dict]:
        """
        List all files in the file system.
        
        Returns:
            List of dictionaries containing file information
        """
        files = []
        for filename in self.directory.list_files():
            try:
                info = self.get_file_info(filename)
                files.append(info)
            except Exception as e:
                self.logger.warning(f"Error getting info for {filename}: {str(e)}")
        
        return files
    
    def file_exists(self, filename: str) -> bool:
        """Check if a file exists."""
        return self.directory.file_exists(filename)
    
    def get_storage_stats(self) -> Dict:
        """
        Get storage statistics.
        
        Returns:
            Dictionary with storage information
        """
        total = self.block_storage.get_total_storage()
        used = self.block_storage.get_used_storage()
        free = self.block_storage.get_free_storage()
        
        return {
            'total_storage': total,
            'used_storage': used,
            'free_storage': free,
            'total_blocks': NUM_BLOCKS,
            'used_blocks': self.block_storage.get_used_block_count(),
            'free_blocks': self.block_storage.get_free_block_count(),
            'utilization': (used / total * 100) if total > 0 else 0,
            'fragmentation': self.fat.get_fragmentation_ratio(),
            'file_count': self.directory.get_file_count()
        }

    def write_file(self, filename: str, data: bytes, append: bool = False) -> bool:
        """
        Write data to a file.
        
        Args:
            filename: Name of the file
            data: Bytes to write
            append: If True, append to existing data; if False, overwrite
            
        Returns:
            True if successful
            
        Raises:
            FileNotFoundError: If file doesn't exist
            DiskFullError: If insufficient space
            FileSizeLimitExceededError: If resulting size exceeds maximum
        """
        self.logger.info(f"Writing to file: {filename}, size: {len(data)}, append: {append}")
        
        if not self.directory.file_exists(filename):
            raise FileNotFoundError(f"File not found: {filename}")
        
        # Get inode
        inode_id = self.directory.get_inode_id(filename)
        inode = self.inode_table.get_inode(inode_id)
        
        # Check write permission
        if not inode.has_permission('w'):
            raise InvalidOperationError(f"Write permission denied for {filename}")
        
        # Calculate new size
        if append:
            new_size = inode.size + len(data)
            write_offset = inode.size
        else:
            new_size = len(data)
            write_offset = 0
            # Clear existing blocks if overwriting
            if inode.blocks:
                for block_id in inode.blocks:
                    block = self.block_storage.get_block(block_id)
                    block.clear()
        
        # Validate new size
        self._validate_file_size(new_size)
        
        # Calculate blocks needed
        blocks_needed = self._calculate_blocks_needed(new_size)
        current_blocks = len(inode.blocks)
        
        # Allocate additional blocks if needed
        if blocks_needed > current_blocks:
            additional_needed = blocks_needed - current_blocks
            try:
                new_blocks = self.fat.allocate_blocks(additional_needed)
                for block_id in new_blocks:
                    inode.add_block(block_id)
                    block = self.block_storage.get_block(block_id)
                    block.allocate()
            except DiskFullError as e:
                self.logger.error(f"Failed to allocate blocks for write: {str(e)}")
                raise
        
        # Write data block by block
        data_written = 0
        block_index = write_offset // BLOCK_SIZE
        offset_in_block = write_offset % BLOCK_SIZE
        
        while data_written < len(data):
            if block_index >= len(inode.blocks):
                break
            
            block_id = inode.blocks[block_index]
            block = self.block_storage.get_block(block_id)
            
            # Calculate how much to write to this block
            remaining_data = len(data) - data_written
            space_in_block = BLOCK_SIZE - offset_in_block
            to_write = min(remaining_data, space_in_block)
            
            # Write to block
            chunk = data[data_written:data_written + to_write]
            block.write(chunk, offset_in_block)
            
            data_written += to_write
            block_index += 1
            offset_in_block = 0  # After first block, always start at 0
        
        # Update inode
        inode.size = new_size
        inode.update_modified_time()
        
        self.logger.info(f"Successfully wrote {data_written} bytes to {filename}")
        return True

    def read_file(self, filename: str) -> bytes:
        """
        Read file contents.
        
        Args:
            filename: Name of the file to read
            
        Returns:
            File contents as bytes
            
        Raises:
            FileNotFoundError: If file doesn't exist
        """
        self.logger.info(f"Reading file: {filename}")
        
        if not self.directory.file_exists(filename):
            raise FileNotFoundError(f"File not found: {filename}")
        
        # Get inode
        inode_id = self.directory.get_inode_id(filename)
        inode = self.inode_table.get_inode(inode_id)
        
        # Check read permission
        if not inode.has_permission('r'):
            raise InvalidOperationError(f"Read permission denied for {filename}")
        
        # Update access time
        inode.update_accessed_time()
        
        # If file is empty, return empty bytes
        if inode.size == 0:
            return b''
        
        # Read data from all blocks
        data = bytearray()
        for block_id in inode.blocks:
            block = self.block_storage.get_block(block_id)
            if block:
                data.extend(block.read())
        
        # Trim to actual file size (important!)
        data = data[:inode.size]
        
        self.logger.info(f"Successfully read {len(data)} bytes from {filename}")
        return bytes(data)
    
    def read_file_as_text(self, filename: str, encoding: str = 'utf-8') -> str:
        """
        Read file contents as text.
        
        Args:
            filename: Name of the file to read
            encoding: Text encoding (default 'utf-8')
            
        Returns:
            File contents as string
        """
        data = self.read_file(filename)
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            self.logger.warning(f"Failed to decode {filename} as text")
            return data.decode(encoding, errors='replace')

    def delete_file(self, filename: str) -> bool:
        """
        Delete a file from the file system.
        
        Args:
            filename: Name of the file to delete
            
        Returns:
            True if successful
            
        Raises:
            FileNotFoundError: If file doesn't exist
        """
        self.logger.info(f"Deleting file: {filename}")
        
        if not self.directory.file_exists(filename):
            raise FileNotFoundError(f"File not found: {filename}")
        
        # Get inode
        inode_id = self.directory.get_inode_id(filename)
        inode = self.inode_table.get_inode(inode_id)
        
        # Check delete permission
        if not inode.has_permission('d'):
            raise InvalidOperationError(f"Delete permission denied for {filename}")
        
        # Get all blocks used by this file
        blocks_to_free = inode.blocks.copy()
        
        # Deallocate blocks in FAT
        if blocks_to_free:
            self.fat.deallocate_blocks(blocks_to_free)
        
        # Clear and deallocate blocks in storage
        for block_id in blocks_to_free:
            block = self.block_storage.get_block(block_id)
            if block:
                block.deallocate()  # This also clears the data
        
        # Remove from directory
        self.directory.remove_file(filename)
        
        # Mark inode as deleted
        self.inode_table.delete_inode(inode_id)
        
        self.logger.info(f"Successfully deleted {filename}")
        return True
    
    def rename_file(self, old_name: str, new_name: str) -> bool:
        """
        Rename a file.
        
        Args:
            old_name: Current filename
            new_name: New filename
            
        Returns:
            True if successful
        """
        self.logger.info(f"Renaming file: {old_name} -> {new_name}")
        
        if not self.directory.file_exists(old_name):
            raise FileNotFoundError(f"File not found: {old_name}")
        
        # Directory handles validation and renaming
        self.directory.rename_file(old_name, new_name)
        
        # Update modified time on inode
        inode_id = self.directory.get_inode_id(new_name)
        inode = self.inode_table.get_inode(inode_id)
        inode.update_modified_time()
        
        self.logger.info(f"Successfully renamed to {new_name}")
        return True

    def save_to_disk(self, filepath: str = "data/filesystem.dat") -> bool:
        """
        Save file system state to disk.
        
        Args:
            filepath: Path to save file
            
        Returns:
            True if successful
        """
        import pickle
        import os
        
        self.logger.info(f"Saving file system to {filepath}")
        
        try:
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            
            # Prepare data for serialization
            fs_data = {
                'directory': self.directory.to_dict(),
                'inode_table': self.inode_table.to_dict(),
                'fat': self.fat.to_dict(),
                'block_data': self._serialize_blocks(),
                'metadata': {
                    'version': '1.0',
                    'saved_at': get_timestamp(),
                    'block_size': BLOCK_SIZE,
                    'num_blocks': NUM_BLOCKS
                }
            }
            
            # Save to file
            with open(filepath, 'wb') as f:
                pickle.dump(fs_data, f)
            
            self.logger.info("File system saved successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to save file system: {str(e)}")
            raise
    
    def load_from_disk(self, filepath: str = "data/filesystem.dat") -> bool:
        """
        Load file system state from disk.
        
        Args:
            filepath: Path to load file
            
        Returns:
            True if successful
        """
        import pickle
        
        self.logger.info(f"Loading file system from {filepath}")
        
        try:
            with open(filepath, 'rb') as f:
                fs_data = pickle.load(f)
            
            # Restore components
            self.directory = Directory.from_dict(fs_data['directory'])
            self.inode_table = InodeTable.from_dict(fs_data['inode_table'])
            self.fat = FAT.from_dict(fs_data['fat'])
            self._deserialize_blocks(fs_data['block_data'])
            
            self.logger.info("File system loaded successfully")
            return True
            
        except FileNotFoundError:
            self.logger.warning(f"No saved file system found at {filepath}")
            return False
        except Exception as e:
            self.logger.error(f"Failed to load file system: {str(e)}")
            raise
    
    def _serialize_blocks(self) -> List[bytes]:
        """Serialize block data for saving."""
        return [bytes(block.data) for block in self.block_storage.blocks]
    
    def _deserialize_blocks(self, block_data: List[bytes]) -> None:
        """Deserialize block data after loading."""
        for i, data in enumerate(block_data):
            if i < len(self.block_storage.blocks):
                self.block_storage.blocks[i].data = bytearray(data)
    
    def format_filesystem(self) -> bool:
        """
        Format the file system (erase all data).
        
        Returns:
            True if successful
        """
        self.logger.warning("Formatting file system - all data will be lost!")
        
        self.directory = Directory()
        self.inode_table = InodeTable()
        self.fat.format()
        self.block_storage.format_blocks()
        
        self.logger.info("File system formatted successfully")
        return True
