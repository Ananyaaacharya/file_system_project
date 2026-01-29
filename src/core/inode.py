"""
Inode (Index Node) implementation for the file system.
Each inode represents metadata for one file.
"""
from datetime import datetime
from typing import List


class Inode:
    """
    Represents file metadata in the file system.
    
    Attributes:
        inode_id (int): Unique identifier for this inode
        size (int): Current file size in bytes
        blocks (List[int]): List of block IDs containing file data
        created_time (datetime): File creation timestamp
        modified_time (datetime): Last modification timestamp
        accessed_time (datetime): Last access timestamp
        permissions (str): Permission string (e.g., 'rwd' for read-write-delete)
        is_deleted (bool): Soft delete flag
    """
    
    def __init__(self, inode_id: int, size: int = 0, permissions: str = "rwd"):
        """
        Initialize a new inode.
        
        Args:
            inode_id: Unique identifier for this inode
            size: Initial file size (default 0)
            permissions: Permission string (default 'rwd')
        """
        self.inode_id = inode_id
        self.size = size
        self.blocks: List[int] = []
        self.created_time = datetime.now()
        self.modified_time = datetime.now()
        self.accessed_time = datetime.now()
        self.permissions = permissions
        self.is_deleted = False
    
    def add_block(self, block_id: int) -> None:
        """Add a block to this inode's block list."""
        if block_id not in self.blocks:
            self.blocks.append(block_id)
    
    def remove_block(self, block_id: int) -> None:
        """Remove a block from this inode's block list."""
        if block_id in self.blocks:
            self.blocks.remove(block_id)
    
    def update_modified_time(self) -> None:
        """Update the modification timestamp to current time."""
        self.modified_time = datetime.now()
    
    def update_accessed_time(self) -> None:
        """Update the access timestamp to current time."""
        self.accessed_time = datetime.now()
    
    def has_permission(self, permission: str) -> bool:
        """
        Check if a specific permission is granted.
        
        Args:
            permission: Single character permission ('r', 'w', or 'd')
            
        Returns:
            True if permission is granted, False otherwise
        """
        return permission in self.permissions
    
    def mark_deleted(self) -> None:
        """Mark this inode as deleted (soft delete)."""
        self.is_deleted = True
    
    def get_num_blocks(self) -> int:
        """Get the number of blocks used by this file."""
        return len(self.blocks)
    
    def __repr__(self) -> str:
        """String representation of the inode."""
        return (f"Inode(id={self.inode_id}, size={self.size}, "
                f"blocks={self.get_num_blocks()}, permissions={self.permissions})")
    
    def to_dict(self) -> dict:
        """Convert inode to dictionary for serialization."""
        return {
            'inode_id': self.inode_id,
            'size': self.size,
            'blocks': self.blocks,
            'created_time': self.created_time.isoformat(),
            'modified_time': self.modified_time.isoformat(),
            'accessed_time': self.accessed_time.isoformat(),
            'permissions': self.permissions,
            'is_deleted': self.is_deleted
        }
    
    @staticmethod
    def from_dict(data: dict) -> 'Inode':
        """Create an inode from dictionary (deserialization)."""
        inode = Inode(data['inode_id'], data['size'], data['permissions'])
        inode.blocks = data['blocks']
        inode.created_time = datetime.fromisoformat(data['created_time'])
        inode.modified_time = datetime.fromisoformat(data['modified_time'])
        inode.accessed_time = datetime.fromisoformat(data['accessed_time'])
        inode.is_deleted = data['is_deleted']
        return inode
