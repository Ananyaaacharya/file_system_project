"""
Final Validation Tests
Verifies all PRD acceptance criteria
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import time
from src.core.filesystem import FileSystem
from src.exceptions import (
    DiskFullError,
    FileSizeLimitExceededError,
    FileNotFoundError,
    FileAlreadyExistsError,
    InvalidFilenameError
)


def test_crud_operations():
    """PRD 15: All CRUD operations function without errors."""
    print("\n[TEST 1] CRUD Operations")
    fs = FileSystem()

    # Create
    fs.create_file("crud_test.txt")
    assert fs.file_exists("crud_test.txt")

    # Write
    fs.write_file("crud_test.txt", b"Hello SimpleFS")

    # Read
    data = fs.read_file("crud_test.txt")
    assert data == b"Hello SimpleFS"

    # Update (overwrite)
    fs.write_file("crud_test.txt", b"Updated content")
    data = fs.read_file("crud_test.txt")
    assert data == b"Updated content"

    # Append
    fs.write_file("crud_test.txt", b" appended", append=True)
    data = fs.read_file("crud_test.txt")
    assert data == b"Updated content appended"

    # Delete
    fs.delete_file("crud_test.txt")
    assert not fs.file_exists("crud_test.txt")

    print("✅ PASS - All CRUD operations work correctly")


def test_metadata_tracking():
    """PRD 15: File metadata accurately tracked and displayed."""
    print("\n[TEST 2] Metadata Tracking")
    fs = FileSystem()

    fs.create_file("meta_test.txt", 1024)
    info = fs.get_file_info("meta_test.txt")

    assert info['filename'] == "meta_test.txt"
    assert info['size'] == 1024
    assert 'created' in info
    assert 'modified' in info
    assert 'accessed' in info
    assert info['permissions'] == "rwd"
    assert info['inode_id'] is not None
    assert info['blocks'] is not None

    print("✅ PASS - File metadata accurately tracked")


def test_allocation_deallocation():
    """PRD 15: File allocation and deallocation working correctly."""
    print("\n[TEST 3] Allocation / Deallocation")
    fs = FileSystem()

    stats_before = fs.get_storage_stats()

    fs.create_file("alloc_test.txt")
    fs.write_file("alloc_test.txt", b"X" * 8192)  # 8KB = 2 blocks

    stats_during = fs.get_storage_stats()
    assert stats_during['used_blocks'] > stats_before['used_blocks']

    fs.delete_file("alloc_test.txt")

    stats_after = fs.get_storage_stats()
    assert stats_after['free_blocks'] == stats_before['free_blocks']

    print("✅ PASS - Allocation and deallocation working correctly")


def test_100_files_in_1mb():
    """PRD 15: At least 100 files storable in 1MB."""
    print("\n[TEST 4] 100 Files in 1MB")
    fs = FileSystem()

    for i in range(100):
        fs.create_file(f"file_{i}.txt", 100)

    files = fs.list_files()
    assert len(files) == 100

    stats = fs.get_storage_stats()
    assert stats['total_storage'] == 1024 * 1024  # 1MB

    print(f"✅ PASS - 100 files stored. Storage used: {stats['utilization']:.1f}%")


def test_no_data_corruption():
    """PRD 15: No data corruption across 100+ operations."""
    print("\n[TEST 5] Data Corruption Check (100+ operations)")
    fs = FileSystem()

    # Write 50 files
    for i in range(50):
        fs.create_file(f"corrupt_{i}.txt")
        fs.write_file(f"corrupt_{i}.txt", f"Data for file {i}".encode())

    # Read and verify all 50
    for i in range(50):
        data = fs.read_file(f"corrupt_{i}.txt")
        assert data == f"Data for file {i}".encode(), f"Corruption in corrupt_{i}.txt"

    # Delete and recreate 25 files
    for i in range(25):
        fs.delete_file(f"corrupt_{i}.txt")
        fs.create_file(f"corrupt_{i}.txt")
        fs.write_file(f"corrupt_{i}.txt", f"New data {i}".encode())

    # Final verification
    for i in range(25):
        data = fs.read_file(f"corrupt_{i}.txt")
        assert data == f"New data {i}".encode()
    for i in range(25, 50):
        data = fs.read_file(f"corrupt_{i}.txt")
        assert data == f"Data for file {i}".encode()

    print("✅ PASS - No data corruption across 150+ operations")


def test_file_size_limit():
    """PRD 15: File size limits enforced (max 512KB)."""
    print("\n[TEST 6] File Size Limit")
    fs = FileSystem()

    # 512KB should work
    fs.create_file("max_size.txt", 512 * 1024)
    print(f"  512KB file created successfully")

    # Over 512KB should fail
    try:
        fs.create_file("too_big.txt", 513 * 1024)
        assert False, "Should have raised error"
    except FileSizeLimitExceededError:
        print(f"  513KB file correctly rejected")

    print("✅ PASS - File size limit enforced")


def test_error_messages():
    """PRD 15: Error messages are clear and actionable."""
    print("\n[TEST 7] Error Messages")
    fs = FileSystem()

    # File not found
    try:
        fs.read_file("nonexistent.txt")
    except FileNotFoundError as e:
        assert "nonexistent.txt" in str(e)
        print(f"  FileNotFound: {e}")

    # Duplicate file
    fs.create_file("dup.txt")
    try:
        fs.create_file("dup.txt")
    except FileAlreadyExistsError as e:
        assert "dup.txt" in str(e)
        print(f"  AlreadyExists: {e}")

    # Invalid filename
    try:
        fs.create_file("bad file!.txt")
    except InvalidFilenameError as e:
        print(f"  InvalidName:   {e}")

    print("✅ PASS - All error messages clear and actionable")


def test_performance_targets():
    """PRD 15: File operations meet latency targets."""
    print("\n[TEST 8] Performance Targets")
    fs = FileSystem()

    # Create
    start = time.time()
    fs.create_file("perf.txt", 1024)
    create_ms = (time.time() - start) * 1000
    assert create_ms < 100
    print(f"  Create:  {create_ms:.2f}ms  (target <100ms)")

    # Write 100KB
    start = time.time()
    fs.write_file("perf.txt", b"X" * (100 * 1024))
    write_ms = (time.time() - start) * 1000
    assert write_ms < 500
    print(f"  Write:   {write_ms:.2f}ms  (target <500ms)")

    # Read 100KB
    start = time.time()
    fs.read_file("perf.txt")
    read_ms = (time.time() - start) * 1000
    assert read_ms < 500
    print(f"  Read:    {read_ms:.2f}ms  (target <500ms)")

    # List
    for i in range(100):
        fs.create_file(f"plist_{i}.txt", 100)
    start = time.time()
    fs.list_files()
    list_ms = (time.time() - start) * 1000
    assert list_ms < 50
    print(f"  List:    {list_ms:.2f}ms  (target <50ms)")

    print("✅ PASS - All latency targets met")


def test_persistence():
    """PRD 15: Persistence across save and load."""
    print("\n[TEST 9] Persistence")
    fs1 = FileSystem()

    fs1.create_file("persist_a.txt")
    fs1.write_file("persist_a.txt", b"Persistent data A")
    fs1.create_file("persist_b.txt")
    fs1.write_file("persist_b.txt", b"Persistent data B")
    fs1.save_to_disk("data/validation_test.dat")

    fs2 = FileSystem()
    fs2.load_from_disk("data/validation_test.dat")

    assert fs2.file_exists("persist_a.txt")
    assert fs2.file_exists("persist_b.txt")
    assert fs2.read_file("persist_a.txt") == b"Persistent data A"
    assert fs2.read_file("persist_b.txt") == b"Persistent data B"

    print("✅ PASS - Persistence works correctly")


def test_rename():
    """PRD 15: Rename works without data loss."""
    print("\n[TEST 10] Rename")
    fs = FileSystem()

    fs.create_file("original.txt")
    fs.write_file("original.txt", b"Important data")
    fs.rename_file("original.txt", "renamed.txt")

    assert not fs.file_exists("original.txt")
    assert fs.file_exists("renamed.txt")
    assert fs.read_file("renamed.txt") == b"Important data"

    print("✅ PASS - Rename works without data loss")


def main():
    """Run all validation tests."""
    print("=" * 60)
    print("FINAL VALIDATION - PRD ACCEPTANCE CRITERIA")
    print("=" * 60)

    tests = [
        test_crud_operations,
        test_metadata_tracking,
        test_allocation_deallocation,
        test_100_files_in_1mb,
        test_no_data_corruption,
        test_file_size_limit,
        test_error_messages,
        test_performance_targets,
        test_persistence,
        test_rename,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            print(f"❌ FAIL - {e}")
            failed += 1

    print("\n" + "=" * 60)
    print(f"RESULTS: {passed} passed, {failed} failed out of {len(tests)} tests")
    print("=" * 60)

    if failed == 0:
        print("\n🎉 ALL ACCEPTANCE CRITERIA MET!")
    else:
        print(f"\n⚠️  {failed} test(s) need attention")

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    exit(main())
