"""
Performance Testing Suite for SimpleFS File System
Tests all operations against PRD requirements
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import time
import psutil
import tracemalloc
from src.core.filesystem import FileSystem


class PerformanceTests:
    """Comprehensive performance testing suite."""
    
    def __init__(self):
        self.fs = FileSystem()
        self.results = {}
        
    def measure_time(self, operation_name, func):
        """Measure execution time of an operation."""
        start = time.time()
        result = func()
        elapsed = (time.time() - start) * 1000  # Convert to milliseconds
        return elapsed, result
    
    def test_file_creation(self):
        """Test file creation performance (Target: <100ms)."""
        print("\n" + "="*60)
        print("TEST 1: File Creation Performance")
        print("="*60)
        
        times = []
        for i in range(10):
            elapsed, _ = self.measure_time(
                "create",
                lambda: self.fs.create_file(f"perf_test_{i}.txt", 1024)
            )
            times.append(elapsed)
        
        avg_time = sum(times) / len(times)
        max_time = max(times)
        min_time = min(times)
        
        print(f"Average: {avg_time:.2f}ms")
        print(f"Min:     {min_time:.2f}ms")
        print(f"Max:     {max_time:.2f}ms")
        print(f"Target:  <100ms")
        print(f"Status:  {'✅ PASS' if avg_time < 100 else '❌ FAIL'}")
        
        self.results['file_creation'] = {
            'avg': avg_time,
            'target': 100,
            'pass': avg_time < 100
        }
        
        return avg_time < 100
    
    def test_file_write(self):
        """Test file write performance (Target: <500ms for 100KB)."""
        print("\n" + "="*60)
        print("TEST 2: File Write Performance (100KB)")
        print("="*60)
        
        self.fs.create_file("write_test.txt")
        data = b"X" * (100 * 1024)
        
        times = []
        for i in range(5):
            elapsed, _ = self.measure_time(
                "write",
                lambda: self.fs.write_file("write_test.txt", data, append=False)
            )
            times.append(elapsed)
        
        avg_time = sum(times) / len(times)
        
        print(f"Average: {avg_time:.2f}ms")
        print(f"Target:  <500ms")
        print(f"Status:  {'✅ PASS' if avg_time < 500 else '❌ FAIL'}")
        
        self.results['file_write'] = {
            'avg': avg_time,
            'target': 500,
            'pass': avg_time < 500
        }
        
        return avg_time < 500
    
    def test_file_read(self):
        """Test file read performance (Target: <500ms for 100KB)."""
        print("\n" + "="*60)
        print("TEST 3: File Read Performance (100KB)")
        print("="*60)
        
        self.fs.create_file("read_test.txt")
        data = b"Y" * (100 * 1024)
        self.fs.write_file("read_test.txt", data)
        
        times = []
        for i in range(5):
            elapsed, _ = self.measure_time(
                "read",
                lambda: self.fs.read_file("read_test.txt")
            )
            times.append(elapsed)
        
        avg_time = sum(times) / len(times)
        
        print(f"Average: {avg_time:.2f}ms")
        print(f"Target:  <500ms")
        print(f"Status:  {'✅ PASS' if avg_time < 500 else '❌ FAIL'}")
        
        self.results['file_read'] = {
            'avg': avg_time,
            'target': 500,
            'pass': avg_time < 500
        }
        
        return avg_time < 500
    
    def test_directory_listing(self):
        """Test directory listing performance (Target: <50ms for 100 files)."""
        print("\n" + "="*60)
        print("TEST 4: Directory Listing Performance")
        print("="*60)
        
        print("Creating 100 test files...")
        for i in range(100):
            self.fs.create_file(f"list_test_{i}.txt", 512)
        
        times = []
        for i in range(10):
            elapsed, _ = self.measure_time(
                "list",
                lambda: self.fs.list_files()
            )
            times.append(elapsed)
        
        avg_time = sum(times) / len(times)
        
        print(f"Average: {avg_time:.2f}ms")
        print(f"Target:  <50ms")
        print(f"Status:  {'✅ PASS' if avg_time < 50 else '❌ FAIL'}")
        
        self.results['directory_listing'] = {
            'avg': avg_time,
            'target': 50,
            'pass': avg_time < 50
        }
        
        return avg_time < 50
    
    def test_memory_usage(self):
        """Test memory usage (Target: <50MB)."""
        print("\n" + "="*60)
        print("TEST 5: Memory Usage")
        print("="*60)
        
        tracemalloc.start()
        process = psutil.Process()
        
        baseline_memory = process.memory_info().rss / 1024 / 1024
        
        fs_test = FileSystem()
        for i in range(50):
            fs_test.create_file(f"mem_test_{i}.txt", 4096)
            fs_test.write_file(f"mem_test_{i}.txt", b"Z" * 4096)
        
        current_memory = process.memory_info().rss / 1024 / 1024
        memory_used = current_memory - baseline_memory
        
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        
        print(f"FS Usage:     {memory_used:.2f} MB")
        print(f"Peak (trace): {peak / 1024 / 1024:.2f} MB")
        print(f"Target:       <50 MB")
        print(f"Status:       {'✅ PASS' if memory_used < 50 else '❌ FAIL'}")
        
        self.results['memory_usage'] = {
            'used': memory_used,
            'target': 50,
            'pass': memory_used < 50
        }
        
        return memory_used < 50
    
    def generate_report(self):
        """Generate performance report."""
        print("\n" + "="*60)
        print("PERFORMANCE TEST SUMMARY")
        print("="*60)
        
        passed = sum(1 for r in self.results.values() if isinstance(r, dict) and r.get('pass', False))
        total = len([r for r in self.results.values() if isinstance(r, dict) and 'pass' in r])
        
        print(f"\nTests Passed: {passed}/{total}")
        
        with open("tests/performance_report.txt", 'w') as f:
            f.write("SimpleFS Performance Test Report\n")
            f.write("="*60 + "\n\n")
            
            for test_name, result in self.results.items():
                if isinstance(result, dict) and 'avg' in result:
                    status = "PASS" if result['pass'] else "FAIL"
                    line = f"{test_name:25} {result['avg']:8.2f}ms  (Target: {result.get('target', 'N/A')}ms)  {status}\n"
                    print(line.strip())
                    f.write(line)
        
        print(f"\n✅ Report saved to: tests/performance_report.txt")
        return passed, total


def main():
    """Run all performance tests."""
    print("="*60)
    print("SimpleFS Performance Testing Suite")
    print("="*60)
    
    tester = PerformanceTests()
    
    try:
        tester.test_file_creation()
        tester.test_file_write()
        tester.test_file_read()
        tester.test_directory_listing()
        tester.test_memory_usage()
        
        passed, total = tester.generate_report()
        
        return 0 if passed == total else 1
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit(main())
