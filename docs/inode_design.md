# Inode Structure Design

## Purpose
An inode (index node) stores all metadata about a file except its name and data.

## Fields Required

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| inode_id | int | Unique identifier | 1, 2, 3... |
| size | int | File size in bytes | 2048 |
| blocks | list[int] | Block IDs where data is stored | [5, 6, 7] |
| created_time | datetime | When file was created | 2025-01-29 10:00:00 |
| modified_time | datetime | Last modification time | 2025-01-29 11:30:00 |
| accessed_time | datetime | Last access time | 2025-01-29 12:00:00 |
| permissions | str | Read/write/delete flags | "rwd" |
| is_deleted | bool | Soft delete flag | False |

## Operations Needed
- Create new inode
- Update timestamps
- Add/remove blocks
- Check permissions
- Mark as deleted
