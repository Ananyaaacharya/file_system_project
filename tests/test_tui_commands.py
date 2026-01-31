"""
Tests for TUI command parsing and execution
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.ui.tui import FileSystemTUI
from io import StringIO
import pytest


def test_tui_initialization():
    """Test TUI initializes correctly."""
    tui = FileSystemTUI()
    assert tui.fs is not None
    assert tui.console is not None
    assert tui.running == False


def test_command_parsing():
    """Test command parsing."""
    tui = FileSystemTUI()
    
    # Test create command
    tui.cmd_create(['test.txt', '100'])
    assert tui.fs.file_exists('test.txt')
    
    # Test write command
    tui.cmd_write(['test.txt', 'Hello', '--append'])
    content = tui.fs.read_file_as_text('test.txt')
    assert 'Hello' in content
    
    # Test delete command (would need Confirm mock)
    # tui.cmd_delete(['test.txt'])


def test_list_formatting():
    """Test list command output."""
    tui = FileSystemTUI()
    
    # Create some files
    tui.cmd_create(['file1.txt', '100'])
    tui.cmd_create(['file2.txt', '200'])
    
    # List should work without errors
    tui.cmd_list([])
    tui.cmd_list(['--detailed'])


def test_status_display():
    """Test status command."""
    tui = FileSystemTUI()
    
    # Should work with empty filesystem
    tui.cmd_status([])
    
    # Create file and check again
    tui.cmd_create(['test.txt', '1000'])
    tui.cmd_status([])


def test_info_display():
    """Test info command."""
    tui = FileSystemTUI()
    
    tui.cmd_create(['info_test.txt', '500'])
    tui.cmd_info(['info_test.txt'])


def test_help_command():
    """Test help command."""
    tui = FileSystemTUI()
    
    # General help
    tui.cmd_help([])
    
    # Specific command help
    tui.cmd_help(['create'])
    tui.cmd_help(['read'])


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
