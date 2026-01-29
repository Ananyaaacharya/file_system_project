"""
Unit tests for File Allocation Table
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.core.fat import FAT
from src.exceptions import DiskFullError
import pytest


def test_fat_creation():
    """Test creating FAT."""
    fat = FAT(num_blocks=10)
    assert fat.num_blocks == 10
    assert fat.free_block_count == 10
    assert len(fat.table) == 10


def test_allocate_blocks():
    """Test allocating blocks."""
    fat = FAT(num_blocks=10)
    allocated = fat.allocate_blocks(3)
    
    assert len(allocated) == 3
    assert fat.free_block_count == 7


def test_allocate_insufficient_space():
    """Test allocation with insufficient space."""
    fat = FAT(num_blocks=5)
    
    with pytest.raises(DiskFullError):
        fat.allocate_blocks(10)


def test_deallocate_blocks():
    """Test deallocating blocks."""
    fat = FAT(num_blocks=10)
    allocated = fat.allocate_blocks(3)
    
    fat.deallocate_blocks(allocated)
    assert fat.free_block_count == 10


def test_block_chain():
    """Test following block chains."""
    fat = FAT(num_blocks=10)
    allocated = fat.allocate_blocks(4)
    
    chain = fat.get_block_chain(allocated[0])
    assert chain == allocated


def test_fragmentation():
    """Test fragmentation calculation."""
    fat = FAT(num_blocks=10)
    
    # Initially no fragmentation
    assert fat.get_fragmentation_ratio() == 0.0
    
    # Allocate some blocks to create fragmentation
    fat.allocate_blocks(2)
    fat.allocate_blocks(2)
