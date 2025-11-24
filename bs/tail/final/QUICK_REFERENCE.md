# Quick Reference - Interview Cheat Sheet

## 🎯 One-Line Problem Statement
"Build a web-based `tail -f` that streams log updates to browsers in real-time without loading TB-sized files into memory"

## 🔑 Key Technical Points

### File Operations Quick Reference
```python
# Seek positions (second parameter)
f.seek(offset, 0)  # 0 = SEEK_SET (from beginning)
f.seek(offset, 1)  # 1 = SEEK_CUR (from current position)  
f.seek(offset, 2)  # 2 = SEEK_END (from end of file)

# Common patterns
f.seek(0, 2)       # Go to end of file
f.tell()           # Get current position (returns byte offset)
f.seek(1000000)    # Jump to 1MB position (O(1) operation!)
```

### Why Each Part Matters

| Component | Purpose | Alternative | Trade-off |
|-----------|---------|-------------|-----------|
| `f.seek()` | Jump to position without reading | Read entire file | O(1) vs O(file_size) memory |
| Binary mode `'rb'` | Precise byte control | Text mode `'r'` | Handle any encoding |
| 1KB chunks | Minimize memory | Larger chunks | Memory vs I/O calls |
| `set()` for clients | No duplicates, O(1) ops | List | Performance |
| Single monitor task | Avoid duplicate reads | Task per client | Resource usage |
| 100ms polling | Simple cross-platform | inotify/FSEvents | Complexity vs real-time |
| JSON format | Language agnostic | Plain text | Structure vs simplicity |
| WebSocket | Full-duplex real-time | HTTP polling | Efficiency |

## 💬 Common Interview Questions & Answers

**Q: "How does it handle a 1TB file?"**
```
A: Never loads full file. Uses f.seek() to jump to positions (O(1)).
   Only reads last 10 lines initially (1KB) and new appended content.
```

**Q: "What's the memory usage?"**
```
A: Constant O(1KB) for initial read + O(new_content_size) for updates.
   NOT O(file_size). A 1TB file uses same memory as 1KB file!
```

**Q: "Why polling instead of file watching?"**
```
A: Simplicity and cross-platform. Trade 100ms latency for no dependencies.
   Production might use inotify (Linux) or FSEvents (macOS).
```

**Q: "How many clients can it handle?"**
```
A: Typically 10,000+ WebSocket connections per server.
   Limited by memory (each connection ~10KB) and file descriptors.
```

**Q: "What if file doesn't exist?"**
```
A: Graceful handling - returns empty list, continues monitoring.
   Could enhance with creation detection.
```

## 🚀 Performance Facts

```python
# File size doesn't matter for these operations:
f.seek(10_000_000_000)  # Jump to 10GB position - instant!
f.tell()                # Get position - instant!

# Only this reads data:
f.read(1024)            # Read 1KB from current position
```

## 🔧 Core Algorithm in 5 Steps

1. **Get last N lines** (without loading file):
   ```python
   # Read backwards in 1KB chunks from EOF
   f.seek(0, 2)  # Go to end
   # Read chunk, split lines, prepend to list
   ```

2. **Send initial data**:
   ```python
   ws.send_text(json.dumps({"lines": last_10_lines}))
   ```

3. **Mark position**:
   ```python
   file_pos = f.tell()  # Remember where we are
   ```

4. **Monitor for new content**:
   ```python
   f.seek(file_pos)  # Jump to last position
   new_lines = [line for line in f]  # Read only NEW lines
   file_pos = f.tell()  # Update position
   ```

5. **Broadcast updates**:
   ```python
   for client in clients:
       client.send_text(json.dumps({"lines": new_lines}))
   ```

## 📊 Complexity Analysis

| Operation | Time | Space | Note |
|-----------|------|-------|------|
| Initial read (last N) | O(N) | O(1KB) | N = bytes to scan, not file size |
| Seek to position | O(1) | O(1) | Instant, regardless of file size |
| Monitor new lines | O(M) | O(M) | M = new content size only |
| Broadcast | O(C) | O(1) | C = client count |

## 🎪 Interview Flex Points

1. **"I'm reading backwards to avoid loading the entire file"**
   - Shows understanding of memory constraints

2. **"Using binary mode for precise byte-level control"**
   - Shows low-level understanding

3. **"Single monitor task prevents duplicate file reads"**
   - Shows optimization thinking

4. **"WebSocket provides full-duplex communication"**
   - Shows protocol knowledge

5. **"Could scale with Redis pub/sub for multiple servers"**
   - Shows system design thinking

## 🛠 Quick Improvements to Mention

```python
# 1. Add buffering (batch updates)
buffer = []
if len(buffer) > 10 or time_elapsed > 1:
    send_buffer()

# 2. Add compression
import gzip
compressed = gzip.compress(message.encode())

# 3. Add authentication
if not validate_token(ws.headers.get("Authorization")):
    await ws.close(code=1008)

# 4. Add rate limiting
@rate_limit(calls=100, period=60)
async def websocket_endpoint(ws):
    ...
```

## 🔴 Red Flags to Avoid

❌ **Don't say:** "Just read the whole file"
✅ **Do say:** "Read only what's needed"

❌ **Don't:** Load file with `f.readlines()`
✅ **Do:** Read backwards in chunks

❌ **Don't:** Create monitor task per client
✅ **Do:** Single shared monitor task

❌ **Don't:** Use HTTP polling
✅ **Do:** Use WebSocket for real-time

## 💻 Test Commands

```bash
# Start server
python server_ultra_simple.py

# Generate logs (pick one)
while :; do echo $RANDOM >> test.log; sleep 1; done
while true; do echo "Log $(date)" >> test.log; sleep 0.5; done
seq inf | while read n; do echo $n >> test.log; sleep 1; done

# Test with large file
dd if=/dev/zero of=test.log bs=1G count=1  # Create 1GB file
echo "New line" >> test.log  # Append to huge file
```

## 🎓 Final Statement for Interview

"This solution efficiently handles TB-scale files by never loading them into memory. It uses seek operations for O(1) positioning, reads only necessary content, and streams updates via WebSocket for real-time communication. The implementation is production-ready with minor enhancements for auth, monitoring, and error handling."
