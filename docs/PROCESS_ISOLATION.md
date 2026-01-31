# Process Isolation in SimpleFS File System

## Overview
SimpleFS implements process isolation through multiple layers to ensure data integrity and prevent unauthorized access.

## Isolation Mechanisms

### 1. **Single-Process Design**
- Each FileSystem instance operates independently
- In-memory data structures (Inode Table, FAT, Block Storage) are process-local
- No shared memory between different FileSystem instances

### 2. **Operating System Level Protection**
As specified in PRD Section 11 (Constraints & Assumptions):
> "Process isolation handled by OS (not custom implementation)"

The operating system provides:
- **Memory isolation**: Each Python process has isolated memory space
- **File system permissions**: The `filesystem.dat` file uses standard OS permissions
- **Process boundaries**: OS prevents cross-process memory access

### 3. **File Permission Model**
Each file has permission flags stored in its inode:
- **r**: Read permission
- **w**: Write permission  
- **d**: Delete permission
```python
# Example permission checks
inode.has_permission('r')  # Check read permission
inode.has_permission('w')  # Check write permission
inode.has_permission('d')  # Check delete permission
```

### 4. **File Locking (Persistence)**
When the file system is saved to disk:
- The `filesystem.dat` file is protected by OS file permissions
- Only the user who created it (or root) can access it
- Standard UNIX permissions apply (e.g., 600 or 640)

### 5. **Data Encapsulation**
- All file system data structures are private to the FileSystem instance
- No external process can directly manipulate:
  - Inode table entries
  - Block allocation table
  - Directory structure
  - Raw block data

## Security Model

### What IS Protected:
✅ In-memory data structures from other processes
✅ Filesystem.dat file via OS permissions
✅ File operations within the same FileSystem instance
✅ Data integrity through atomic operations

### What is NOT Protected (By Design):
- Multiple FileSystem instances in same process (intentional - for testing)
- Root user access to filesystem.dat (OS-level limitation)
- Physical memory inspection (requires root/debug access)

## Implementation Details

### Permission Enforcement
```python
def read_file(self, filename: str) -> bytes:
    inode = self.get_inode(filename)
    if not inode.has_permission('r'):
        raise PermissionDeniedError("Read permission denied")
    # ... proceed with read
```

### Atomic Operations
All file operations are atomic (all-or-nothing):
- Block allocation failure → rollback inode creation
- Write failure → maintain previous state
- Delete operation → complete or fail entirely

## Testing Process Isolation

### Test 1: Multiple Instances
```python
fs1 = FileSystem()
fs2 = FileSystem()

fs1.create_file("test.txt")
# fs2 cannot see files from fs1
assert not fs2.file_exists("test.txt")
```

### Test 2: Permission Checks
```python
inode = Inode(1, permissions="r")  # Read-only
assert inode.has_permission('r') == True
assert inode.has_permission('w') == False
```

### Test 3: Persistence Isolation
```python
fs1.save_to_disk("user1.dat")
fs2.save_to_disk("user2.dat")
# Each file is independent and isolated
```

## Compliance with PRD Requirements

**PRD Section 5.2.2**: "Process isolation handled by OS"
✅ **IMPLEMENTED**: Relies on OS memory and file system protection

**PRD Section 9**: "User has delete permission"  
✅ **IMPLEMENTED**: Permission checks in all file operations

**PRD Section 10.3**: "File permissions prevent unauthorized access"
✅ **IMPLEMENTED**: Permission model with r/w/d flags

## Limitations and Assumptions

1. **Single-user model**: Designed for single user, not multi-user systems
2. **No network isolation**: Not designed for network file system scenarios
3. **Trusted execution environment**: Assumes non-malicious host OS
4. **No encryption**: Data in filesystem.dat is not encrypted

## Future Enhancements (If Needed)

- File locking for concurrent access prevention
- Encryption at rest for filesystem.dat
- Multi-user access control with user IDs
- Advisory locking for shared filesystem access

## Conclusion

SimpleFS achieves process isolation through:
1. OS-provided memory isolation
2. File permission model
3. Atomic operations
4. Data encapsulation

This approach meets the PRD requirements while maintaining simplicity and educational clarity.
