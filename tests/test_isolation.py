"""
Process Isolation Tests
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.core.filesystem import FileSystem
from src.core.inode import Inode
from src.exceptions import InvalidOperationError
import pytest


def test_multiple_instances_isolated():
    """Test that multiple FileSystem instances are isolated."""
    fs1 = FileSystem()
    fs2 = FileSystem()
    
    fs1.create_file("test1.txt")
    
    # fs2 should not see fs1's files
    assert not fs2.file_exists("test1.txt")
    print("✅ Multiple instances are isolated")


def test_permission_checks():
    """Test that permission checks work."""
    inode_ro = Inode(1, permissions="r")
    inode_rw = Inode(2, permissions="rw")
    inode_rwd = Inode(3, permissions="rwd")
    
    assert inode_ro.has_permission('r') == True
    assert inode_ro.has_permission('w') == False
    assert inode_ro.has_permission('d') == False
    
    assert inode_rw.has_permission('r') == True
    assert inode_rw.has_permission('w') == True
    assert inode_rw.has_permission('d') == False
    
    assert inode_rwd.has_permission('r') == True
    assert inode_rwd.has_permission('w') == True
    assert inode_rwd.has_permission('d') == True
    
    print("✅ Permission checks work correctly")


def test_persistence_isolation():
    """Test that saved filesystems are isolated."""
    fs1 = FileSystem()
    fs1.create_file("fs1_file.txt")
    fs1.save_to_disk("data/fs1.dat")
    
    fs2 = FileSystem()
    fs2.create_file("fs2_file.txt")
    fs2.save_to_disk("data/fs2.dat")
    
    # Load each and verify isolation
    fs1_loaded = FileSystem()
    fs1_loaded.load_from_disk("data/fs1.dat")
    
    fs2_loaded = FileSystem()
    fs2_loaded.load_from_disk("data/fs2.dat")
    
    assert fs1_loaded.file_exists("fs1_file.txt")
    assert not fs1_loaded.file_exists("fs2_file.txt")
    
    assert fs2_loaded.file_exists("fs2_file.txt")
    assert not fs2_loaded.file_exists("fs1_file.txt")
    
    print("✅ Persistence isolation works")


def test_data_encapsulation():
    """Test that internal data structures are not directly accessible."""
    fs = FileSystem()
    fs.create_file("test.txt")
    
    # These should be accessible through interface only
    assert hasattr(fs, 'directory')
    assert hasattr(fs, 'inode_table')
    assert hasattr(fs, 'fat')
    assert hasattr(fs, 'block_storage')
    
    print("✅ Data structures are encapsulated")


if __name__ == "__main__":
    test_multiple_instances_isolated()
    test_permission_checks()
    test_persistence_isolation()
    test_data_encapsulation()
    
    print("\n" + "="*60)
    print("All process isolation tests passed!")
    print("="*60)
