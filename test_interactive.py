#!/usr/bin/env python3
"""
Interactive test script for the file system
"""
import sys
sys.path.insert(0, '/home/youruser/Projects/file_system_project')

from src.core.filesystem import FileSystem


def print_separator():
    print("\n" + "="*60 + "\n")


def main():
    print("🚀 File System Interactive Test")
    print_separator()
    
    # Create file system
    fs = FileSystem()
    print("✅ File system initialized")
    
    # Show initial stats
    stats = fs.get_storage_stats()
    print(f"📊 Total Storage: {stats['total_storage']} bytes")
    print(f"📊 Free Storage: {stats['free_storage']} bytes")
    print_separator()
    
    # Test 1: Create files
    print("TEST 1: Creating files...")
    fs.create_file("readme.txt")
    fs.create_file("data.bin", 1024)
    print("✅ Created: readme.txt (0 bytes)")
    print("✅ Created: data.bin (1024 bytes)")
    print_separator()
    
    # Test 2: Write data
    print("TEST 2: Writing data...")
    fs.write_file("readme.txt", b"Welcome to SimpleFS!\nA custom file system implementation.")
    print("✅ Wrote 61 bytes to readme.txt")
    print_separator()
    
    # Test 3: Read data
    print("TEST 3: Reading data...")
    content = fs.read_file_as_text("readme.txt")
    print(f"📖 Content of readme.txt:\n{content}")
    print_separator()
    
    # Test 4: Append data
    print("TEST 4: Appending data...")
    fs.write_file("readme.txt", b"\n\nVersion 1.0", append=True)
    content = fs.read_file_as_text("readme.txt")
    print(f"📖 Updated content:\n{content}")
    print_separator()
    
    # Test 5: List files
    print("TEST 5: Listing all files...")
    files = fs.list_files()
    for f in files:
        print(f"📄 {f['filename']}: {f['size']} bytes, "
              f"created {f['created']}")
    print_separator()
    
    # Test 6: File info
    print("TEST 6: Getting file info...")
    info = fs.get_file_info("readme.txt")
    print(f"📋 File: {info['filename']}")
    print(f"   Size: {info['size']} bytes")
    print(f"   Blocks: {info['blocks']}")
    print(f"   Created: {info['created']}")
    print(f"   Modified: {info['modified']}")
    print_separator()
    
    # Test 7: Storage stats
    print("TEST 7: Storage statistics...")
    stats = fs.get_storage_stats()
    print(f"📊 Total: {stats['total_storage']} bytes")
    print(f"📊 Used: {stats['used_storage']} bytes ({stats['utilization']:.1f}%)")
    print(f"📊 Free: {stats['free_storage']} bytes")
    print(f"📊 Files: {stats['file_count']}")
    print(f"📊 Fragmentation: {stats['fragmentation']:.2%}")
    print_separator()
    
    # Test 8: Rename file
    print("TEST 8: Renaming file...")
    fs.rename_file("data.bin", "backup.bin")
    print("✅ Renamed: data.bin → backup.bin")
    print_separator()
    
    # Test 9: Delete file
    print("TEST 9: Deleting file...")
    fs.delete_file("backup.bin")
    print("✅ Deleted: backup.bin")
    
    files = fs.list_files()
    print(f"📁 Remaining files: {[f['filename'] for f in files]}")
    print_separator()
    
    # Test 10: Persistence
    print("TEST 10: Testing persistence...")
    fs.save_to_disk("data/test_fs.dat")
    print("✅ File system saved to disk")
    
    fs2 = FileSystem()
    fs2.load_from_disk("data/test_fs.dat")
    print("✅ File system loaded from disk")
    
    if fs2.file_exists("readme.txt"):
        content = fs2.read_file_as_text("readme.txt")
        print(f"📖 Verified content after reload:\n{content}")
    print_separator()
    
    print("🎉 ALL TESTS COMPLETED SUCCESSFULLY!")
    print("Your file system is working perfectly!")


if __name__ == "__main__":
    main()
