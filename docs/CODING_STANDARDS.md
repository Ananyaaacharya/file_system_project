# Coding Standards

## Python Style Guide (PEP 8)

### Naming Conventions
- Classes: `PascalCase` (e.g., `FileSystem`, `InodeTable`)
- Functions: `snake_case` (e.g., `create_file`, `allocate_blocks`)
- Constants: `UPPER_SNAKE_CASE` (e.g., `BLOCK_SIZE`, `MAX_FILES`)
- Variables: `snake_case` (e.g., `file_name`, `block_id`)

### Formatting
- Indentation: 4 spaces (no tabs)
- Line length: Max 100 characters
- Blank lines: 2 between classes, 1 between methods

### Documentation
- Every function needs a docstring
- Complex logic needs inline comments

### Example:
```python
class FileSystem:
    """Main file system class managing all operations."""
    
    def create_file(self, filename, size):
        """
        Create a new file in the file system.
        
        Args:
            filename (str): Name of the file to create
            size (int): Initial size in bytes
            
        Returns:
            bool: True if successful, False otherwise
        """
        pass
```
