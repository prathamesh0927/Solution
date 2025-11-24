# How the File Reading Works (for TB-sized files)

## Timeline Example:

### 1. Initial State
```
test.log (1TB file):
[...999GB of old logs...]
Line 99999998: Old log
Line 99999999: Old log
Line 100000000: Last line <-- EOF (End of File)
```
**file_pos = 1TB** (pointing to EOF)

### 2. New lines are appended
```
test.log:
[...999GB of old logs...]
Line 99999998: Old log
Line 99999999: Old log
Line 100000000: Last line <-- file_pos was here
Line 100000001: NEW LINE 1
Line 100000002: NEW LINE 2
Line 100000003: NEW LINE 3 <-- EOF now here
```

### 3. Monitor reads ONLY from file_pos to EOF
```python
f.seek(file_pos)  # Jump to Line 100000000 position
new = [line.strip() for line in f]  # Read ONLY lines 100000001-100000003
file_pos = f.tell()  # Update to new EOF position
```

**Result**: Only 3 new lines read, NOT 1TB!

## Memory Usage:
- **Initial last 10 lines**: ~1KB (reads backwards in chunks)
- **Monitoring new lines**: Only the new appended bytes
- **Never loads entire file**: Works with PB (petabyte) files!

## Key Points:
1. `f.seek()` is O(1) - instant jump to any position
2. Reading from position X to EOF only reads that range
3. We track position to never re-read old content
4. Perfect for log files that only append new data
