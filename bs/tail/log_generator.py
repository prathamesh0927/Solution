"""
Test script to generate log entries for testing the log watcher
"""
import time
import random
import datetime
import argparse
from pathlib import Path


class LogGenerator:
    """Generates sample log entries for testing"""
    
    def __init__(self, file_path="test.log", interval=1.0):
        self.file_path = file_path
        self.interval = interval
        self.log_levels = ["INFO", "DEBUG", "WARNING", "ERROR", "CRITICAL"]
        self.modules = ["auth", "database", "api", "cache", "worker", "scheduler"]
        self.messages = [
            "Request processed successfully",
            "Database connection established",
            "Cache hit for key: user_{}",
            "API rate limit reached for IP: {}",
            "Background job completed in {} seconds",
            "User {} logged in successfully",
            "Failed to connect to external service",
            "Memory usage at {}%",
            "Query executed in {} ms",
            "Session expired for user {}",
            "New deployment started",
            "Health check passed",
            "Configuration reloaded",
            "Metrics collected successfully",
            "Backup completed",
        ]
    
    def generate_log_entry(self):
        """Generate a single log entry"""
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        level = random.choice(self.log_levels)
        module = random.choice(self.modules)
        message = random.choice(self.messages)
        
        # Add some dynamic data to messages
        if "{}" in message:
            placeholders = message.count("{}")
            if placeholders == 1:
                message = message.format(random.randint(1, 1000))
            else:
                values = [random.randint(1, 1000) for _ in range(placeholders)]
                message = message.format(*values)
        
        return f"[{timestamp}] [{level}] [{module}] {message}"
    
    def create_initial_log(self, lines=20):
        """Create initial log file with some entries"""
        print(f"Creating initial log file with {lines} entries...")
        with open(self.file_path, "w") as f:
            for i in range(lines):
                entry = self.generate_log_entry()
                f.write(entry + "\n")
                f.flush()
        print(f"Initial log file created: {self.file_path}")
    
    def append_logs_continuously(self):
        """Continuously append log entries to the file"""
        print(f"Starting continuous log generation (interval: {self.interval}s)")
        print("Press Ctrl+C to stop...")
        
        try:
            with open(self.file_path, "a") as f:
                while True:
                    # Generate 1-3 entries at a time
                    num_entries = random.randint(1, 3)
                    for _ in range(num_entries):
                        entry = self.generate_log_entry()
                        f.write(entry + "\n")
                        f.flush()  # Ensure immediate write
                        print(f"✓ {entry}")
                    
                    # Wait before next batch
                    time.sleep(self.interval)
                    
        except KeyboardInterrupt:
            print("\nLog generation stopped.")
    
    def generate_burst(self, count=100):
        """Generate a burst of log entries"""
        print(f"Generating burst of {count} log entries...")
        with open(self.file_path, "a") as f:
            for i in range(count):
                entry = self.generate_log_entry()
                f.write(entry + "\n")
                if i % 10 == 0:
                    f.flush()  # Flush periodically
            f.flush()  # Final flush
        print(f"Burst generation completed: {count} entries added")


def main():
    parser = argparse.ArgumentParser(description="Log file generator for testing")
    parser.add_argument(
        "--file", 
        default="test.log", 
        help="Path to the log file (default: test.log)"
    )
    parser.add_argument(
        "--mode", 
        choices=["init", "continuous", "burst"],
        default="continuous",
        help="Generation mode: init (create initial file), continuous (append continuously), burst (generate burst)"
    )
    parser.add_argument(
        "--interval", 
        type=float, 
        default=1.0,
        help="Interval between log entries in continuous mode (default: 1.0 seconds)"
    )
    parser.add_argument(
        "--lines",
        type=int,
        default=20,
        help="Number of initial lines for init mode (default: 20)"
    )
    parser.add_argument(
        "--burst-count",
        type=int,
        default=100,
        help="Number of entries for burst mode (default: 100)"
    )
    
    args = parser.parse_args()
    
    generator = LogGenerator(args.file, args.interval)
    
    if args.mode == "init":
        generator.create_initial_log(args.lines)
    elif args.mode == "continuous":
        # Create initial file if it doesn't exist
        if not Path(args.file).exists():
            generator.create_initial_log(args.lines)
        generator.append_logs_continuously()
    elif args.mode == "burst":
        generator.generate_burst(args.burst_count)


if __name__ == "__main__":
    main()
