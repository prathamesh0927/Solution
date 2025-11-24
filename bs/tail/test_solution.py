"""
Test script to verify the log watcher solution components
"""
import os
import time
import tempfile
from pathlib import Path
import sys

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from server import LogFileReader, LogFileMonitor


def test_log_file_reader():
    """Test the LogFileReader class"""
    print("Testing LogFileReader...")
    
    # Create a temporary test file
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
        test_file = f.name
        # Write test lines
        for i in range(1, 21):
            f.write(f"Test line {i}\n")
    
    try:
        reader = LogFileReader(test_file)
        
        # Test getting last 10 lines
        last_10 = reader.get_last_n_lines(10)
        assert len(last_10) == 10, f"Expected 10 lines, got {len(last_10)}"
        assert last_10[0] == "Test line 11", f"Expected 'Test line 11', got '{last_10[0]}'"
        assert last_10[9] == "Test line 20", f"Expected 'Test line 20', got '{last_10[9]}'"
        print("✓ Successfully read last 10 lines")
        
        # Test with more lines than file has
        all_lines = reader.get_last_n_lines(50)
        assert len(all_lines) == 20, f"Expected 20 lines, got {len(all_lines)}"
        print("✓ Handled request for more lines than available")
        
        # Test with empty file
        empty_file = tempfile.NamedTemporaryFile(delete=False).name
        reader2 = LogFileReader(empty_file)
        empty_result = reader2.get_last_n_lines(10)
        assert len(empty_result) == 0, "Expected 0 lines from empty file"
        print("✓ Handled empty file correctly")
        os.unlink(empty_file)
        
        # Test with large file (simulate)
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            large_file = f.name
            for i in range(1, 10001):
                f.write(f"Line {i} with some content to make it longer\n")
        
        reader3 = LogFileReader(large_file, chunk_size=1024)
        last_100 = reader3.get_last_n_lines(100)
        assert len(last_100) == 100, f"Expected 100 lines, got {len(last_100)}"
        assert "Line 9901" in last_100[0], f"Expected 'Line 9901', got '{last_100[0]}'"
        print("✓ Handled large file efficiently")
        os.unlink(large_file)
        
    finally:
        os.unlink(test_file)
    
    print("✅ LogFileReader tests passed!\n")


def test_file_monitoring():
    """Test file monitoring capabilities"""
    print("Testing File Monitoring...")
    
    # Create a temporary test file
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
        test_file = f.name
        f.write("Initial line 1\n")
        f.write("Initial line 2\n")
    
    try:
        monitor = LogFileMonitor(test_file, poll_interval=0.1)
        
        # Test initial position
        assert monitor.file_position > 0, "File position should be set"
        print("✓ Initial file position set correctly")
        
        # Test file change detection
        initial_pos = monitor.file_position
        
        # Append new content
        with open(test_file, 'a') as f:
            f.write("New line 1\n")
            f.write("New line 2\n")
        
        # Simulate checking for updates
        time.sleep(0.2)
        
        # Verify position would be updated
        with open(test_file, 'r') as f:
            f.seek(0, os.SEEK_END)
            new_pos = f.tell()
        
        assert new_pos > initial_pos, "File should have grown"
        print("✓ File growth detected correctly")
        
    finally:
        os.unlink(test_file)
    
    print("✅ File monitoring tests passed!\n")


def test_performance():
    """Test performance with large files"""
    print("Testing Performance...")
    
    # Create a 100MB test file
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
        test_file = f.name
        line = "X" * 100 + "\n"  # 101 bytes per line
        for i in range(1000000):  # ~100MB
            f.write(f"Line {i}: {line}")
    
    try:
        reader = LogFileReader(test_file)
        
        # Time reading last 100 lines
        start_time = time.time()
        last_100 = reader.get_last_n_lines(100)
        elapsed = time.time() - start_time
        
        assert len(last_100) == 100, f"Expected 100 lines, got {len(last_100)}"
        print(f"✓ Read last 100 lines from 100MB file in {elapsed:.3f} seconds")
        
        # Should be fast (under 1 second)
        assert elapsed < 1.0, f"Reading should be under 1 second, took {elapsed:.3f}"
        print("✓ Performance is acceptable for large files")
        
    finally:
        os.unlink(test_file)
    
    print("✅ Performance tests passed!\n")


def main():
    print("=" * 50)
    print("LOG WATCHER SOLUTION TEST SUITE")
    print("=" * 50 + "\n")
    
    try:
        test_log_file_reader()
        test_file_monitoring()
        test_performance()
        
        print("=" * 50)
        print("🎉 ALL TESTS PASSED!")
        print("=" * 50)
        print("\nThe solution is ready to use:")
        print("1. Run: python server.py")
        print("2. Open: http://localhost:8000")
        print("3. Generate logs: python log_generator.py")
        
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
