"""
File Allocation Table (FAT) - tracks block allocation and file organization.
"""
from typing import List, Optional, Dict
import sys
sys.path.insert(0, '/home/claude/Projects/file_system_project')
from config.settings import NUM_BLOCKS
from src.exceptions import DiskFullError


class FAT:
    """
    File Allocation Table - manages block allocation using linked list approach.
    
    Each entry in the table either:
    - Points to the next block in the chain (for allocated blocks)
    - Contains -1 to indicate end of chain
    - Contains None to indicate free block
    
    Attributes:
        table (List[Optional[int]]): The allocation table
        num_blocks (int): Total number of blocks
    """
    
    def __init__(self, num_blocks: int = NUM_BLOCKS):
        """
        Initialize FAT with all blocks marked as free.
        
        Args:
            num_blocks: Total number of blocks in the system
        """
        self.num_blocks = num_blocks
        # None = free, -1 = end of chain, positive int = next block
        self.table: List[Optional[int]] = [None] * num_blocks
        self.free_block_count = num_blocks
    
    def is_free(self, block_id: int) -> bool:
        """Check if a block is free."""
        if 0 <= block_id < self.num_blocks:
            return self.table[block_id] is None
        return False
    
    def allocate_blocks(self, num_blocks: int) -> List[int]:
        """
        Allocate a chain of blocks.
        
        Args:
            num_blocks: Number of consecutive blocks needed
            
        Returns:
            List of allocated block IDs
            
        Raises:
            DiskFullError: If insufficient free blocks available
        """
        if num_blocks > self.free_block_count:
            raise DiskFullError(
                f"Insufficient space: need {num_blocks} blocks, "
                f"only {self.free_block_count} available"
            )
        
        allocated = []
        for block_id in range(self.num_blocks):
            if self.is_free(block_id):
                allocated.append(block_id)
                if len(allocated) == num_blocks:
                    break
        
        # Link the blocks together
        for i in range(len(allocated) - 1):
            self.table[allocated[i]] = allocated[i + 1]
        
        # Mark the last block as end of chain
        if allocated:
            self.table[allocated[-1]] = -1
        
        self.free_block_count -= len(allocated)
        return allocated
    
    def deallocate_blocks(self, block_ids: List[int]) -> None:
        """
        Free a list of blocks.
        
        Args:
            block_ids: List of block IDs to free
        """
        for block_id in block_ids:
            if 0 <= block_id < self.num_blocks:
                self.table[block_id] = None
                self.free_block_count += 1
    
    def get_block_chain(self, start_block: int) -> List[int]:
        """
        Follow the chain starting from a block and return all blocks in order.
        
        Args:
            start_block: Starting block ID
            
        Returns:
            List of block IDs in the chain
        """
        chain = []
        current = start_block
        
        while current is not None and current != -1:
            if current < 0 or current >= self.num_blocks:
                break
            chain.append(current)
            current = self.table[current]
        
        return chain
    
    def get_free_blocks(self) -> List[int]:
        """Get list of all free block IDs."""
        return [i for i in range(self.num_blocks) if self.is_free(i)]
    
    def get_fragmentation_ratio(self) -> float:
        """
        Calculate fragmentation ratio (0.0 = no fragmentation, 1.0 = highly fragmented).
        
        Returns:
            Fragmentation ratio as a float
        """
        if self.free_block_count == 0:
            return 0.0
        
        free_blocks = self.get_free_blocks()
        if not free_blocks:
            return 0.0
        
        # Count gaps between free blocks
        gaps = 0
        for i in range(len(free_blocks) - 1):
            if free_blocks[i + 1] - free_blocks[i] > 1:
                gaps += 1
        
        max_gaps = len(free_blocks) - 1
        if max_gaps == 0:
            return 0.0
        
        return gaps / max_gaps
    
    def format(self) -> None:
        """Format the FAT (mark all blocks as free)."""
        self.table = [None] * self.num_blocks
        self.free_block_count = self.num_blocks
    
    def to_dict(self) -> dict:
        """Convert FAT to dictionary for serialization."""
        return {
            'table': self.table,
            'num_blocks': self.num_blocks,
            'free_block_count': self.free_block_count
        }
    
    @staticmethod
    def from_dict(data: dict) -> 'FAT':
        """Create FAT from dictionary (deserialization)."""
        fat = FAT(data['num_blocks'])
        fat.table = data['table']
        fat.free_block_count = data['free_block_count']
        return fat
