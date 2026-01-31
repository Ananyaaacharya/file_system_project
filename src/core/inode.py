"""
Inode structure for file/directory metadata.
"""
from datetime import datetime


class Inode:
    """Represents file or directory metadata."""
    
    def __init__(self, inode_id: int, name: str = "", size: int = 0, 
                 permissions: str = "rwd", is_directory: bool = False):
        self.inode_id = inode_id
        self.name = name
        self.size = size
        self.blocks = []
        self.permissions = permissions
        self.is_directory = is_directory
        self.is_deleted = False
        self.is_locked = False  # NEW: file locking
        self.locked_by = None   # NEW: who locked it
        
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.created_time = now
        self.modified_time = now
        self.accessed_time = now
        
        # For directories: track children
        self.children = {} if is_directory else None  # {name: inode_id}
    
    def add_block(self, block_id: int):
        """Add a block to this inode."""
        if block_id not in self.blocks:
            self.blocks.append(block_id)
    
    def remove_block(self, block_id: int):
        """Remove a block from this inode."""
        if block_id in self.blocks:
            self.blocks.remove(block_id)
    
    def get_num_blocks(self) -> int:
        """Get number of blocks used."""
        return len(self.blocks)
    
    def update_modified_time(self):
        """Update modification timestamp."""
        self.modified_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def update_accessed_time(self):
        """Update access timestamp."""
        self.accessed_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def has_permission(self, perm: str) -> bool:
        """Check if permission is granted."""
        return perm in self.permissions
    
    def lock(self, user: str = "system"):
        """Lock the file."""
        self.is_locked = True
        self.locked_by = user
    
    def unlock(self):
        """Unlock the file."""
        self.is_locked = False
        self.locked_by = None
    
    def is_file(self) -> bool:
        """Check if this is a file."""
        return not self.is_directory
    
    def add_child(self, name: str, child_inode_id: int):
        """Add a child to directory."""
        if self.is_directory:
            self.children[name] = child_inode_id
    
    def remove_child(self, name: str):
        """Remove a child from directory."""
        if self.is_directory and name in self.children:
            del self.children[name]
    
    def get_child(self, name: str) -> int:
        """Get child inode ID."""
        if self.is_directory:
            return self.children.get(name)
        return None
    
    def list_children(self):
        """List all children names."""
        if self.is_directory:
            return list(self.children.keys())
        return []
    
    def to_dict(self) -> dict:
        """Serialize to dictionary."""
        return {
            'inode_id': self.inode_id,
            'name': self.name,
            'size': self.size,
            'blocks': self.blocks.copy(),
            'permissions': self.permissions,
            'is_directory': self.is_directory,
            'is_deleted': self.is_deleted,
            'is_locked': self.is_locked,
            'locked_by': self.locked_by,
            'created_time': self.created_time,
            'modified_time': self.modified_time,
            'accessed_time': self.accessed_time,
            'children': self.children.copy() if self.children else None
        }
    
    @staticmethod
    def from_dict(data: dict) -> 'Inode':
        """Deserialize from dictionary."""
        inode = Inode(
            data['inode_id'],
            data.get('name', ''),
            data['size'],
            data.get('permissions', 'rwd'),
            data.get('is_directory', False)
        )
        inode.blocks = data['blocks']
        inode.is_deleted = data.get('is_deleted', False)
        inode.is_locked = data.get('is_locked', False)
        inode.locked_by = data.get('locked_by')
        inode.created_time = data['created_time']
        inode.modified_time = data['modified_time']
        inode.accessed_time = data['accessed_time']
        inode.children = data.get('children')
        return inode
