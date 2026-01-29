"""
Unit tests for Inode class
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.core.inode import Inode
import pytest


def test_inode_creation():
    """Test creating a new inode."""
    inode = Inode(1, size=1024, permissions="rwd")
    assert inode.inode_id == 1
    assert inode.size == 1024
    assert inode.permissions == "rwd"
    assert inode.is_deleted == False
    assert len(inode.blocks) == 0


def test_add_block():
    """Test adding blocks to inode."""
    inode = Inode(1)
    inode.add_block(5)
    inode.add_block(6)
    assert inode.blocks == [5, 6]
    assert inode.get_num_blocks() == 2


def test_remove_block():
    """Test removing blocks from inode."""
    inode = Inode(1)
    inode.add_block(5)
    inode.add_block(6)
    inode.remove_block(5)
    assert inode.blocks == [6]


def test_permissions():
    """Test permission checking."""
    inode = Inode(1, permissions="rw")
    assert inode.has_permission('r') == True
    assert inode.has_permission('w') == True
    assert inode.has_permission('d') == False


def test_mark_deleted():
    """Test marking inode as deleted."""
    inode = Inode(1)
    assert inode.is_deleted == False
    inode.mark_deleted()
    assert inode.is_deleted == True


def test_inode_serialization():
    """Test converting inode to/from dictionary."""
    inode = Inode(1, size=2048)
    inode.add_block(3)
    
    # Convert to dict
    data = inode.to_dict()
    assert data['inode_id'] == 1
    assert data['size'] == 2048
    
    # Convert back from dict
    restored = Inode.from_dict(data)
    assert restored.inode_id == 1
    assert restored.size == 2048
    assert restored.blocks == [3]
