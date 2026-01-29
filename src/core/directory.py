"""
Directory management - maps filenames to inodes.
"""
from typing import Dict, List, Optional
import re
import sys
sys.path.insert(0, '/home/claude/Projects/file_system_project')
from config.settings import MAX_FILENAME_LENGTH, MAX_FILES
from src.exceptions import (
    FileAlreadyExistsError, 
    InvalidFilenameError,
    FileNotFoundError
)


class Directory:
    """
    Manages the directory structure (flat, single-level).
    Maps filenames to inode IDs.
    
    Attributes:
        entries (Dict[str, int]): Maps filename to inode_id
    """
    
    def __init__(self):
        """Initialize an empty directory."""
        self.entries: Dict[str, int] = {}
    
    @staticmethod
    def validate_filename(filename: str) -> bool:
        """
        Validate filename according to rules.
        
        Rules:
        - Max 255 characters
        - Alphanumeric, underscore, dash, and period only
        - Cannot be empty
        - Cannot be just "." or ".."
        
        Args:
            filename: The filename to validate
            
        Returns:
            True if valid
            
        Raises:
            InvalidFilenameError: If filename is invalid
        """
        if not filename:
            raise InvalidFilenameError("Filename cannot be empty")
        
        if filename in [".", ".."]:
            raise InvalidFilenameError(f"Invalid filename: {filename}")
        
        if len(filename) > MAX_FILENAME_LENGTH:
            raise InvalidFilenameError(
                f"Filename too long: {len(filename)} chars "
                f"(max {MAX_FILENAME_LENGTH})"
            )
        
        # Only allow alphanumeric, underscore, dash, and period
        if not re.match(r'^[a-zA-Z0-9._-]+$', filename):
            raise InvalidFilenameError(
                f"Filename contains invalid characters: {filename}"
            )
        
        return True
    
    def add_file(self, filename: str, inode_id: int) -> None:
        """
        Add a file to the directory.
        
        Args:
            filename: Name of the file
            inode_id: ID of the inode for this file
            
        Raises:
            FileAlreadyExistsError: If filename already exists
            InvalidFilenameError: If filename is invalid
        """
        self.validate_filename(filename)
        
        if filename in self.entries:
            raise FileAlreadyExistsError(f"File already exists: {filename}")
        
        if len(self.entries) >= MAX_FILES:
            raise InvalidFilenameError(
                f"Maximum file limit reached ({MAX_FILES})"
            )
        
        self.entries[filename] = inode_id
    
    def remove_file(self, filename: str) -> int:
        """
        Remove a file from the directory.
        
        Args:
            filename: Name of the file to remove
            
        Returns:
            The inode_id of the removed file
            
        Raises:
            FileNotFoundError: If file doesn't exist
        """
        if filename not in self.entries:
            raise FileNotFoundError(f"File not found: {filename}")
        
        inode_id = self.entries[filename]
        del self.entries[filename]
        return inode_id
    
    def get_inode_id(self, filename: str) -> int:
        """
        Get the inode ID for a filename.
        
        Args:
            filename: Name of the file
            
        Returns:
            The inode_id
            
        Raises:
            FileNotFoundError: If file doesn't exist
        """
        if filename not in self.entries:
            raise FileNotFoundError(f"File not found: {filename}")
        
        return self.entries[filename]
    
    def file_exists(self, filename: str) -> bool:
        """Check if a file exists in the directory."""
        return filename in self.entries
    
    def list_files(self) -> List[str]:
        """Get a list of all filenames in the directory."""
        return list(self.entries.keys())
    
    def get_file_count(self) -> int:
        """Get the number of files in the directory."""
        return len(self.entries)
    
    def rename_file(self, old_name: str, new_name: str) -> None:
        """
        Rename a file in the directory.
        
        Args:
            old_name: Current filename
            new_name: New filename
            
        Raises:
            FileNotFoundError: If old file doesn't exist
            FileAlreadyExistsError: If new filename already exists
            InvalidFilenameError: If new filename is invalid
        """
        self.validate_filename(new_name)
        
        if old_name not in self.entries:
            raise FileNotFoundError(f"File not found: {old_name}")
        
        if new_name in self.entries:
            raise FileAlreadyExistsError(f"File already exists: {new_name}")
        
        inode_id = self.entries[old_name]
        del self.entries[old_name]
        self.entries[new_name] = inode_id
    
    def to_dict(self) -> dict:
        """Convert directory to dictionary for serialization."""
        return {'entries': self.entries}
    
    @staticmethod
    def from_dict(data: dict) -> 'Directory':
        """Create directory from dictionary (deserialization)."""
        directory = Directory()
        directory.entries = data['entries']
        return directory
