#!/usr/bin/env python3
"""Ultra-minimal: 15 lines"""
import time
from datetime import datetime

# Create test.log if not exists
open("test.log", "a").close()

print("📝 Generating logs... (Ctrl+C to stop)")
i = 1
while True:
    with open("test.log", "a") as f:
        log = f"[{datetime.now():%H:%M:%S}] Log entry {i}"
        f.write(log + "\n")
        print(f"✓ {log}")
    i += 1
    time.sleep(1)
