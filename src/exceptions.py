"""
Custom exceptions for the file system
"""

class FileSystemError(Exception):
    """Base exception for all file system errors."""
    pass

class FileNotFoundError(FileSystemError):
    """Raised when a file doesn't exist."""
    pass

class FileAlreadyExistsError(FileSystemError):
    """Raised when trying to create a file that already exists."""
    pass

class DiskFullError(FileSystemError):
    """Raised when there's insufficient space."""
    pass

class InvalidFilenameError(FileSystemError):
    """Raised when filename is invalid."""
    pass

class FileSizeLimitExceededError(FileSystemError):
    """Raised when file size exceeds maximum allowed."""
    pass

class PermissionDeniedError(FileSystemError):
    """Raised when operation is not permitted."""
    pass

class InvalidOperationError(FileSystemError):
    """Raised when operation is invalid in current state."""
    pass
