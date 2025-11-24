#!/usr/bin/env python3
"""
Minimal log generator - Just appends timestamps
Perfect for interview demos
"""
import time
import sys
from datetime import datetime

def generate_logs(file="test.log", interval=1.0, initial_lines=10):
    """Simple log generator that appends timestamps"""
    
    # Create initial file if needed
    try:
        with open(file, 'r'):
            print(f"Appending to existing file: {file}")
    except FileNotFoundError:
        print(f"Creating new log file with {initial_lines} lines...")
        with open(file, 'w') as f:
            for i in range(1, initial_lines + 1):
                f.write(f"Initial log line {i} - {datetime.now()}\n")
        print(f"Created: {file}")
    
    # Continuously append timestamps
    print(f"Generating logs every {interval} seconds...")
    print("Press Ctrl+C to stop\n")
    
    count = 1
    try:
        with open(file, 'a') as f:
            while True:
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
                line = f"Log entry #{count} - {timestamp}"
                f.write(line + "\n")
                f.flush()  # Immediate write
                print(f"✓ {line}")
                count += 1
                time.sleep(interval)
    except KeyboardInterrupt:
        print("\n✋ Stopped")

if __name__ == "__main__":
    # Simple command line usage
    file = sys.argv[1] if len(sys.argv) > 1 else "test.log"
    interval = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
    
    generate_logs(file, interval)
