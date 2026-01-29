"""
Block Storage - manages the virtual disk blocks.
Each block is a fixed-size chunk of storage (default 4KB).
"""
from typing import List, Optional
import sys
sys.path.insert(0, '/home/claude/Projects/file_system_project')
from config.settings import BLOCK_SIZE, NUM_BLOCKS


class Block:
    """
    Represents a single storage block.
    
    Attributes:
        block_id (int): Unique identifier for this block
        data (bytearray): The actual data stored in this block
        is_free (bool): Whether this block is available for allocation
    """
    
    def __init__(self, block_id: int, size: int = BLOCK_SIZE):
        """
        Initialize a new block.
        
        Args:
            block_id: Unique identifier for this block
            size: Size of the block in bytes (default from config)
        """
        self.block_id = block_id
        self.data = bytearray(size)
        self.is_free = True
    
    def write(self, data: bytes, offset: int = 0) -> int:
        """
        Write data to this block.
        
        Args:
            data: Bytes to write
            offset: Starting position in block
            
        Returns:
            Number of bytes written
        """
        bytes_to_write = min(len(data), len(self.data) - offset)
        self.data[offset:offset + bytes_to_write] = data[:bytes_to_write]
        return bytes_to_write
    
    def read(self, size: int = None, offset: int = 0) -> bytes:
        """
        Read data from this block.
        
        Args:
            size: Number of bytes to read (None = all)
            offset: Starting position in block
            
        Returns:
            The requested data as bytes
        """
        if size is None:
            return bytes(self.data[offset:])
        return bytes(self.data[offset:offset + size])
    
    def clear(self) -> None:
        """Clear all data in this block (set to zeros)."""
        self.data = bytearray(len(self.data))
    
    def allocate(self) -> None:
        """Mark this block as allocated."""
        self.is_free = False
    
    def deallocate(self) -> None:
        """Mark this block as free and clear its data."""
        self.is_free = True
        self.clear()


class BlockStorage:
    """
    Manages the collection of all blocks (virtual disk).
    
    Attributes:
        blocks (List[Block]): List of all blocks in the system
        block_size (int): Size of each block in bytes
        num_blocks (int): Total number of blocks
    """
    
    def __init__(self, num_blocks: int = NUM_BLOCKS, block_size: int = BLOCK_SIZE):
        """
        Initialize block storage.
        
        Args:
            num_blocks: Total number of blocks to create
            block_size: Size of each block in bytes
        """
        self.block_size = block_size
        self.num_blocks = num_blocks
        self.blocks: List[Block] = [Block(i, block_size) for i in range(num_blocks)]
    
    def get_block(self, block_id: int) -> Optional[Block]:
        """
        Get a block by its ID.
        
        Args:
            block_id: The block ID to retrieve
            
        Returns:
            The Block object if valid ID, None otherwise
        """
        if 0 <= block_id < self.num_blocks:
            return self.blocks[block_id]
        return None
    
    def get_free_blocks(self) -> List[int]:
        """
        Get list of all free block IDs.
        
        Returns:
            List of block IDs that are available
        """
        return [block.block_id for block in self.blocks if block.is_free]
    
    def get_free_block_count(self) -> int:
        """Get the number of free blocks."""
        return len(self.get_free_blocks())
    
    def get_used_block_count(self) -> int:
        """Get the number of used (allocated) blocks."""
        return self.num_blocks - self.get_free_block_count()
    
    def get_total_storage(self) -> int:
        """Get total storage capacity in bytes."""
        return self.num_blocks * self.block_size
    
    def get_used_storage(self) -> int:
        """Get used storage in bytes."""
        return self.get_used_block_count() * self.block_size
    
    def get_free_storage(self) -> int:
        """Get free storage in bytes."""
        return self.get_free_block_count() * self.block_size
    
    def format_blocks(self) -> None:
        """Format all blocks (clear all data and mark as free)."""
        for block in self.blocks:
            block.deallocate()
