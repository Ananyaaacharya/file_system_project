"""
Integration tests for complete FileSystem operations
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.core.filesystem import FileSystem
from src.exceptions import FileNotFoundError, FileAlreadyExistsError, DiskFullError
import pytest


@pytest.fixture
def fs():
    """Create a fresh file system for each test."""
    return FileSystem()


def test_create_and_list(fs):
    """Test creating files and listing them."""
    fs.create_file("test1.txt", 100)
    fs.create_file("test2.txt", 200)
    
    files = fs.list_files()
    assert len(files) == 2
    
    filenames = [f['filename'] for f in files]
    assert "test1.txt" in filenames
    assert "test2.txt" in filenames


def test_write_and_read(fs):
    """Test writing and reading file data."""
    fs.create_file("test.txt")
    
    test_data = b"Hello, File System!"
    fs.write_file("test.txt", test_data)
    
    read_data = fs.read_file("test.txt")
    assert read_data == test_data


def test_write_text_and_read_text(fs):
    """Test writing and reading text files."""
    fs.create_file("poem.txt")
    
    text = "Roses are red,\nViolets are blue,\nFile systems are cool,\nAnd so are you!"
    fs.write_file("poem.txt", text.encode('utf-8'))
    
    read_text = fs.read_file_as_text("poem.txt")
    assert read_text == text


def test_append_data(fs):
    """Test appending data to existing file."""
    fs.create_file("log.txt")
    
    fs.write_file("log.txt", b"Line 1\n")
    fs.write_file("log.txt", b"Line 2\n", append=True)
    fs.write_file("log.txt", b"Line 3\n", append=True)
    
    content = fs.read_file("log.txt")
    assert content == b"Line 1\nLine 2\nLine 3\n"


def test_overwrite_data(fs):
    """Test overwriting file data."""
    fs.create_file("data.txt")
    
    fs.write_file("data.txt", b"Original content")
    fs.write_file("data.txt", b"New content", append=False)
    
    content = fs.read_file("data.txt")
    assert content == b"New content"


def test_delete_file(fs):
    """Test deleting files."""
    fs.create_file("temp.txt", 100)
    assert fs.file_exists("temp.txt")
    
    fs.delete_file("temp.txt")
    assert not fs.file_exists("temp.txt")
    
    # Should be able to create again
    fs.create_file("temp.txt", 100)
    assert fs.file_exists("temp.txt")


def test_rename_file(fs):
    """Test renaming files."""
    fs.create_file("old.txt")
    fs.write_file("old.txt", b"Some data")
    
    fs.rename_file("old.txt", "new.txt")
    
    assert not fs.file_exists("old.txt")
    assert fs.file_exists("new.txt")
    assert fs.read_file("new.txt") == b"Some data"


def test_file_info(fs):
    """Test getting file information."""
    fs.create_file("info.txt", 1024)
    
    info = fs.get_file_info("info.txt")
    assert info['filename'] == "info.txt"
    assert info['size'] == 1024
    assert 'created' in info
    assert 'modified' in info


def test_storage_stats(fs):
    """Test storage statistics."""
    stats = fs.get_storage_stats()
    
    assert stats['total_storage'] > 0
    assert stats['free_storage'] == stats['total_storage']
    assert stats['used_storage'] == 0
    assert stats['file_count'] == 0
    
    # Create some files
    fs.create_file("file1.txt", 4096)
    fs.create_file("file2.txt", 4096)
    
    stats = fs.get_storage_stats()
    assert stats['used_storage'] > 0
    assert stats['file_count'] == 2


def test_large_file_write_read(fs):
    """Test writing and reading a larger file."""
    fs.create_file("large.bin")
    
    # Create 50KB of data
    large_data = b"X" * (50 * 1024)
    fs.write_file("large.bin", large_data)
    
    read_data = fs.read_file("large.bin")
    assert len(read_data) == len(large_data)
    assert read_data == large_data


def test_multiple_operations_sequence(fs):
    """Test a complete sequence of operations."""
    # Create
    fs.create_file("sequence.txt")
    
    # Write
    fs.write_file("sequence.txt", b"Step 1")
    
    # Read
    assert fs.read_file("sequence.txt") == b"Step 1"
    
    # Append
    fs.write_file("sequence.txt", b" Step 2", append=True)
    assert fs.read_file("sequence.txt") == b"Step 1 Step 2"
    
    # Rename
    fs.rename_file("sequence.txt", "completed.txt")
    assert fs.read_file("completed.txt") == b"Step 1 Step 2"
    
    # Delete
    fs.delete_file("completed.txt")
    assert not fs.file_exists("completed.txt")


def test_persistence(fs, tmp_path):
    """Test saving and loading file system."""
    # Create some files
    fs.create_file("persistent1.txt")
    fs.write_file("persistent1.txt", b"Data 1")
    
    fs.create_file("persistent2.txt")
    fs.write_file("persistent2.txt", b"Data 2")
    
    # Save
    save_path = str(tmp_path / "test_fs.dat")
    fs.save_to_disk(save_path)
    
    # Create new file system and load
    fs2 = FileSystem()
    fs2.load_from_disk(save_path)
    
    # Verify data persisted
    assert fs2.file_exists("persistent1.txt")
    assert fs2.file_exists("persistent2.txt")
    assert fs2.read_file("persistent1.txt") == b"Data 1"
    assert fs2.read_file("persistent2.txt") == b"Data 2"


def test_error_file_not_found(fs):
    """Test error when file not found."""
    with pytest.raises(FileNotFoundError):
        fs.read_file("nonexistent.txt")
    
    with pytest.raises(FileNotFoundError):
        fs.delete_file("nonexistent.txt")


def test_error_duplicate_file(fs):
    """Test error when creating duplicate file."""
    fs.create_file("duplicate.txt")
    
    with pytest.raises(FileAlreadyExistsError):
        fs.create_file("duplicate.txt")


def test_space_reclamation(fs):
    """Test that space is properly reclaimed after deletion."""
    # Get initial free space
    initial_stats = fs.get_storage_stats()
    initial_free = initial_stats['free_storage']
    
    # Create and write a file
    fs.create_file("temp.txt")
    fs.write_file("temp.txt", b"X" * 10000)
    
    # Check space is used
    used_stats = fs.get_storage_stats()
    assert used_stats['free_storage'] < initial_free
    
    # Delete file
    fs.delete_file("temp.txt")
    
    # Check space is reclaimed
    final_stats = fs.get_storage_stats()
    assert final_stats['free_storage'] == initial_free


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
