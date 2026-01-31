"""
Inode table management.
"""
from src.core.inode import Inode
from src.exceptions import FileNotFoundError, InvalidOperationError


class InodeTable:
    """Manages all inodes in the file system."""
    
    def __init__(self):
        self.inodes = {}
        self.next_inode_id = 0
    
    def create_inode(self, name: str = "", size: int = 0, permissions: str = "rwd", is_directory: bool = False) -> Inode:
        """Create a new inode."""
        inode_id = self.next_inode_id
        self.next_inode_id += 1
        
        inode = Inode(inode_id, name, size, permissions, is_directory)
        self.inodes[inode_id] = inode
        
        return inode
    
    def get_inode(self, inode_id: int) -> Inode:
        """Get inode by ID."""
        if inode_id not in self.inodes:
            raise FileNotFoundError(f"Inode {inode_id} not found")
        
        inode = self.inodes[inode_id]
        
        if inode.is_deleted:
            raise FileNotFoundError(f"Inode {inode_id} has been deleted")
        
        return inode
    
    def delete_inode(self, inode_id: int):
        """Mark inode as deleted."""
        if inode_id not in self.inodes:
            raise FileNotFoundError(f"Inode {inode_id} not found")
        
        self.inodes[inode_id].is_deleted = True
    
    def get_all_inodes(self):
        """Get all active inodes."""
        return {iid: inode for iid, inode in self.inodes.items() if not inode.is_deleted}
    
    def to_dict(self) -> dict:
        """Serialize to dictionary."""
        return {
            'inodes': {iid: inode.to_dict() for iid, inode in self.inodes.items()},
            'next_inode_id': self.next_inode_id
        }
    
    @staticmethod
    def from_dict(data: dict) -> 'InodeTable':
        """Deserialize from dictionary."""
        table = InodeTable()
        table.next_inode_id = data['next_inode_id']
        table.inodes = {
            int(iid): Inode.from_dict(inode_data)
            for iid, inode_data in data['inodes'].items()
        }
        return table
