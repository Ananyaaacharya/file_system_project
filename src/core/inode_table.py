"""
Inode Table - manages all inodes in the file system.
"""
from typing import Dict, Optional, List
from src.core.inode import Inode
from src.exceptions import FileNotFoundError


class InodeTable:
    """
    Manages the collection of all inodes in the file system.
    
    Attributes:
        inodes (Dict[int, Inode]): Dictionary mapping inode_id to Inode objects
        next_inode_id (int): Counter for generating new inode IDs
    """
    
    def __init__(self):
        """Initialize an empty inode table."""
        self.inodes: Dict[int, Inode] = {}
        self.next_inode_id = 1
    
    def create_inode(self, size: int = 0, permissions: str = "rwd") -> Inode:
        """
        Create a new inode and add it to the table.
        
        Args:
            size: Initial file size
            permissions: Permission string
            
        Returns:
            The newly created Inode object
        """
        inode = Inode(self.next_inode_id, size, permissions)
        self.inodes[self.next_inode_id] = inode
        self.next_inode_id += 1
        return inode
    
    def get_inode(self, inode_id: int) -> Optional[Inode]:
        """
        Retrieve an inode by its ID.
        
        Args:
            inode_id: The inode ID to look up
            
        Returns:
            The Inode object if found, None otherwise
        """
        return self.inodes.get(inode_id)
    
    def delete_inode(self, inode_id: int) -> bool:
        """
        Delete an inode from the table.
        
        Args:
            inode_id: The inode ID to delete
            
        Returns:
            True if deleted, False if not found
        """
        if inode_id in self.inodes:
            self.inodes[inode_id].mark_deleted()
            return True
        return False
    
    def get_all_active_inodes(self) -> List[Inode]:
        """Get all inodes that are not marked as deleted."""
        return [inode for inode in self.inodes.values() if not inode.is_deleted]
    
    def get_inode_count(self) -> int:
        """Get the total number of active (non-deleted) inodes."""
        return len(self.get_all_active_inodes())
    
    def to_dict(self) -> dict:
        """Convert inode table to dictionary for serialization."""
        return {
            'inodes': {inode_id: inode.to_dict() 
                      for inode_id, inode in self.inodes.items()},
            'next_inode_id': self.next_inode_id
        }
    
    @staticmethod
    def from_dict(data: dict) -> 'InodeTable':
        """Create inode table from dictionary (deserialization)."""
        table = InodeTable()
        table.next_inode_id = data['next_inode_id']
        for inode_id_str, inode_data in data['inodes'].items():
            inode_id = int(inode_id_str)
            table.inodes[inode_id] = Inode.from_dict(inode_data)
        return table
