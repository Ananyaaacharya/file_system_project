# Performance Optimizations

## Implemented Optimizations

### 1. Data Structure Choices
- **Dictionary for Inode Table**: O(1) lookup by inode_id
- **Dictionary for Directory**: O(1) lookup by filename
- **List for Block Storage**: O(1) access by block_id
- **FAT Table**: O(1) block lookup

### 2. Block Allocation Strategy
- **Pre-allocated block array**: Avoids dynamic allocation overhead
- **Linked allocation**: No external fragmentation
- **Efficient free block tracking**: Bitmap for quick availability check

### 3. Memory Efficiency
- **Fixed block size (4KB)**: Reduces memory fragmentation
- **Lazy loading**: Blocks allocated only when needed
- **Efficient serialization**: Pickle for fast save/load

### 4. Algorithm Complexity

| Operation | Time Complexity | Space Complexity |
|-----------|----------------|------------------|
| Create File | O(1) | O(1) |
| Read File | O(n) where n = blocks | O(n) |
| Write File | O(n) where n = blocks | O(n) |
| Delete File | O(n) where n = blocks | O(1) |
| List Files | O(m) where m = files | O(m) |
| Find File | O(1) | O(1) |

### 5. I/O Optimization
- **Batch block operations**: Write multiple blocks in sequence
- **Minimal disk access**: In-memory operations with periodic saves
- **Efficient block traversal**: Follow FAT chain without seeking

## No Busy-Waiting
- All operations are direct (no polling loops)
- Event-driven I/O in GUI
- No spinlocks or active waiting
