"""
Unit tests for Block Storage
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.core.block_storage import Block, BlockStorage
import pytest


def test_block_creation():
    """Test creating a new block."""
    block = Block(0, size=4096)
    assert block.block_id == 0
    assert len(block.data) == 4096
    assert block.is_free == True


def test_block_write_read():
    """Test writing and reading block data."""
    block = Block(0, size=100)
    data = b"Hello World"
    bytes_written = block.write(data)
    
    assert bytes_written == len(data)
    read_data = block.read(size=len(data))
    assert read_data == data


def test_block_clear():
    """Test clearing block data."""
    block = Block(0, size=100)
    block.write(b"Hello World")
    block.clear()
    
    assert block.read(size=11) == b'\x00' * 11


def test_block_storage_creation():
    """Test creating block storage."""
    storage = BlockStorage(num_blocks=10, block_size=100)
    assert storage.num_blocks == 10
    assert storage.block_size == 100
    assert len(storage.blocks) == 10


def test_get_free_blocks():
    """Test getting free blocks."""
    storage = BlockStorage(num_blocks=10)
    free_blocks = storage.get_free_blocks()
    assert len(free_blocks) == 10
    
    # Allocate a block
    storage.blocks[0].allocate()
    free_blocks = storage.get_free_blocks()
    assert len(free_blocks) == 9
    assert 0 not in free_blocks


def test_storage_statistics():
    """Test storage statistics."""
    storage = BlockStorage(num_blocks=10, block_size=100)
    
    assert storage.get_total_storage() == 1000  # 10 * 100
    assert storage.get_free_storage() == 1000
    assert storage.get_used_storage() == 0
    
    # Allocate 3 blocks
    for i in range(3):
        storage.blocks[i].allocate()
    
    assert storage.get_free_block_count() == 7
    assert storage.get_used_block_count() == 3
