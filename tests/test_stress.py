"""
Stress Testing Suite for SimpleFS
Tests system limits and edge cases
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.core.filesystem import FileSystem
from src.exceptions import DiskFullError, FileSizeLimitExceededError
import time


class StressTests:
    """Stress testing suite."""
    
    def __init__(self):
        self.results = {}
    
    def test_max_files(self):
        """Test creating maximum number of files (256)."""
        print("\n" + "="*60)
        print("STRESS TEST 1: Maximum Files (256)")
        print("="*60)
        
        fs = FileSystem()
        
        try:
            for i in range(256):
                fs.create_file(f"stress_{i}.txt", 100)
                if (i + 1) % 50 == 0:
                    print(f"Created {i + 1} files...")
            
            files = fs.list_files()
            print(f"✅ Successfully created {len(files)} files")
            print(f"Status: PASS")
            
            self.results['max_files'] = {'count': len(files), 'pass': True}
            return True
            
        except Exception as e:
            print(f"❌ Failed at file creation: {str(e)}")
            self.results['max_files'] = {'pass': False, 'error': str(e)}
            return False
    
    def test_disk_full(self):
        """Test disk full scenario."""
        print("\n" + "="*60)
        print("STRESS TEST 2: Disk Full Scenario")
        print("="*60)
        
        fs = FileSystem()
        
        try:
            file_count = 0
            while True:
                fs.create_file(f"fill_{file_count}.txt", 4096)
                file_count += 1
                
        except DiskFullError:
            print(f"✅ Disk full detected after {file_count} files")
            print(f"Status: PASS - Error handling works")
            
            stats = fs.get_storage_stats()
            print(f"Storage used: {stats['utilization']:.1f}%")
            
            self.results['disk_full'] = {'files': file_count, 'pass': True}
            return True
            
        except Exception as e:
            print(f"❌ Unexpected error: {str(e)}")
            self.results['disk_full'] = {'pass': False, 'error': str(e)}
            return False
    
    def test_large_file(self):
        """Test maximum file size (512KB limit)."""
        print("\n" + "="*60)
        print("STRESS TEST 3: Large File (512KB limit)")
        print("="*60)
        
        fs = FileSystem()
        
        try:
            # Try to create file at limit
            fs.create_file("large_file.txt", 512 * 1024)
            fs.write_file("large_file.txt", b"X" * (512 * 1024))
            print(f"✅ Created 512KB file successfully")
            
            # Try to exceed limit
            try:
                fs.create_file("too_large.txt", 513 * 1024)
                print(f"❌ Should have rejected oversized file")
                self.results['large_file'] = {'pass': False}
                return False
            except FileSizeLimitExceededError:
                print(f"✅ Correctly rejected oversized file")
                print(f"Status: PASS")
                self.results['large_file'] = {'pass': True}
                return True
                
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            self.results['large_file'] = {'pass': False, 'error': str(e)}
            return False
    
    def test_rapid_operations(self):
        """Test rapid consecutive operations."""
        print("\n" + "="*60)
        print("STRESS TEST 4: Rapid Operations")
        print("="*60)
        
        fs = FileSystem()
        
        try:
            start = time.time()
            
            # 100 rapid operations
            for i in range(100):
                fs.create_file(f"rapid_{i}.txt", 512)
                fs.write_file(f"rapid_{i}.txt", b"Test" * 128)
                fs.read_file(f"rapid_{i}.txt")
                fs.delete_file(f"rapid_{i}.txt")
            
            elapsed = time.time() - start
            ops_per_sec = 400 / elapsed  # 4 ops * 100
            
            print(f"✅ Completed 400 operations in {elapsed:.2f}s")
            print(f"Operations/sec: {ops_per_sec:.1f}")
            print(f"Status: PASS")
            
            self.results['rapid_ops'] = {'ops_per_sec': ops_per_sec, 'pass': True}
            return True
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            self.results['rapid_ops'] = {'pass': False, 'error': str(e)}
            return False
    
    def test_fragmentation(self):
        """Test fragmentation after many operations."""
        print("\n" + "="*60)
        print("STRESS TEST 5: Fragmentation")
        print("="*60)
        
        fs = FileSystem()
        
        try:
            # Create many files
            for i in range(50):
                fs.create_file(f"frag_{i}.txt", 2048)
            
            # Delete every other file
            for i in range(0, 50, 2):
                fs.delete_file(f"frag_{i}.txt")
            
            # Check fragmentation
            stats = fs.get_storage_stats()
            frag = stats['fragmentation']
            
            print(f"Fragmentation: {frag:.1%}")
            print(f"Status: {'✅ PASS' if frag < 0.7 else '⚠️ WARNING'}")
            
            self.results['fragmentation'] = {'frag': frag, 'pass': frag < 0.7}
            return frag < 0.7
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            self.results['fragmentation'] = {'pass': False, 'error': str(e)}
            return False
    
    def test_persistence_stress(self):
        """Test save/load under stress."""
        print("\n" + "="*60)
        print("STRESS TEST 6: Persistence Stress")
        print("="*60)
        
        try:
            # Create FS with many files
            fs1 = FileSystem()
            for i in range(100):
                fs1.create_file(f"persist_{i}.txt", 1024)
                fs1.write_file(f"persist_{i}.txt", f"Data {i}".encode() * 100)
            
            # Save
            fs1.save_to_disk("data/stress_test.dat")
            print(f"✅ Saved 100 files")
            
            # Load
            fs2 = FileSystem()
            fs2.load_from_disk("data/stress_test.dat")
            files = fs2.list_files()
            
            # Verify
            if len(files) == 100:
                print(f"✅ Loaded 100 files correctly")
                print(f"Status: PASS")
                self.results['persistence'] = {'pass': True}
                return True
            else:
                print(f"❌ File count mismatch: {len(files)}")
                self.results['persistence'] = {'pass': False}
                return False
                
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            self.results['persistence'] = {'pass': False, 'error': str(e)}
            return False
    
    def generate_report(self):
        """Generate stress test report."""
        print("\n" + "="*60)
        print("STRESS TEST SUMMARY")
        print("="*60)
        
        passed = sum(1 for r in self.results.values() if r.get('pass', False))
        total = len(self.results)
        
        print(f"\nTests Passed: {passed}/{total}")
        
        with open("tests/stress_report.txt", 'w') as f:
            f.write("SimpleFS Stress Test Report\n")
            f.write("="*60 + "\n\n")
            
            for test_name, result in self.results.items():
                status = "PASS" if result.get('pass', False) else "FAIL"
                line = f"{test_name:25} {status}\n"
                print(line.strip())
                f.write(line)
                
                if 'error' in result:
                    f.write(f"  Error: {result['error']}\n")
        
        print(f"\n✅ Report saved to: tests/stress_report.txt")
        return passed, total


def main():
    """Run all stress tests."""
    print("="*60)
    print("SimpleFS Stress Testing Suite")
    print("="*60)
    
    tester = StressTests()
    
    try:
        tester.test_max_files()
        tester.test_disk_full()
        tester.test_large_file()
        tester.test_rapid_operations()
        tester.test_fragmentation()
        tester.test_persistence_stress()
        
        passed, total = tester.generate_report()
        
        return 0 if passed == total else 1
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit(main())
