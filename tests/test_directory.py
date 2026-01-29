"""
Unit tests for Directory
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.core.directory import Directory
from src.exceptions import (
    FileAlreadyExistsError,
    InvalidFilenameError,
    FileNotFoundError
)
import pytest


def test_directory_creation():
    """Test creating a directory."""
    directory = Directory()
    assert directory.get_file_count() == 0


def test_add_file():
    """Test adding a file to directory."""
    directory = Directory()
    directory.add_file("test.txt", 1)
    
    assert directory.file_exists("test.txt")
    assert directory.get_inode_id("test.txt") == 1


def test_duplicate_filename():
    """Test adding duplicate filename."""
    directory = Directory()
    directory.add_file("test.txt", 1)
    
    with pytest.raises(FileAlreadyExistsError):
        directory.add_file("test.txt", 2)


def test_invalid_filename():
    """Test adding invalid filename."""
    directory = Directory()
    
    with pytest.raises(InvalidFilenameError):
        directory.add_file("", 1)
    
    with pytest.raises(InvalidFilenameError):
        directory.add_file("file with spaces.txt", 1)


def test_remove_file():
    """Test removing a file."""
    directory = Directory()
    directory.add_file("test.txt", 1)
    
    inode_id = directory.remove_file("test.txt")
    assert inode_id == 1
    assert not directory.file_exists("test.txt")


def test_remove_nonexistent_file():
    """Test removing non-existent file."""
    directory = Directory()
    
    with pytest.raises(FileNotFoundError):
        directory.remove_file("nonexistent.txt")


def test_list_files():
    """Test listing files."""
    directory = Directory()
    directory.add_file("file1.txt", 1)
    directory.add_file("file2.txt", 2)
    
    files = directory.list_files()
    assert len(files) == 2
    assert "file1.txt" in files
    assert "file2.txt" in files


def test_rename_file():
    """Test renaming a file."""
    directory = Directory()
    directory.add_file("old.txt", 1)
    
    directory.rename_file("old.txt", "new.txt")
    
    assert not directory.file_exists("old.txt")
    assert directory.file_exists("new.txt")
    assert directory.get_inode_id("new.txt") == 1
