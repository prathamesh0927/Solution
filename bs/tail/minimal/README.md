# Minimal Log Watcher - Interview Version

## Core Requirements
1. **Efficiently read last N lines** from potentially large files
2. **Monitor file for changes** (like `tail -f`)
3. **Stream updates in real-time** to web clients
4. **No page refresh** - continuous streaming

## Essential Components

### 1. **Efficient Last N Lines Algorithm** (~20 lines)
```python
def get_last_n_lines(filepath, n=10):
    """Read from end of file backwards - O(n) not O(file_size)"""
    # Key: Use seek() to start from end
    # Read chunks backwards until we have n lines
```

### 2. **File Monitoring** (~15 lines)
```python
async def watch_file():
    """Poll file for new content"""
    # Track file position
    # Read only new content from last position
    # Broadcast to all clients
```

### 3. **WebSocket Handler** (~10 lines)
```python
async def handle_client(websocket):
    # Send initial last 10 lines
    # Add to client list
    # Start monitoring if first client
```

## Two Minimal Versions

### Version 1: FastAPI + WebSocket (150 lines)
**File:** `server_minimal.py`
- Uses FastAPI framework
- HTML embedded in Python
- Single file solution
- Good for showing framework knowledge

**Run:**
```bash
pip install fastapi uvicorn websockets
python server_minimal.py
# Open http://localhost:8000
```

### Version 2: Pure WebSocket (120 lines)
**File:** `server_ultra_minimal.py`
- No framework, just websockets library
- Even more minimal
- Shows core concepts clearly

**Run:**
```bash
pip install websockets
python server_ultra_minimal.py
# Open minimal_client.html in browser
```

## Interview Key Points

### 1. **Efficiency for Large Files**
- **DON'T**: Read entire file into memory
- **DO**: Use `seek()` and read from end in chunks
- **Complexity**: O(n) where n = lines to retrieve, NOT O(file_size)

### 2. **Real-time Updates**
- **DON'T**: Send entire file on each update
- **DO**: Track file position, send only new lines
- **Technology**: WebSockets for bidirectional, or SSE for server→client only

### 3. **Multiple Clients**
- Maintain set of connected clients
- Broadcast updates to all
- Start/stop monitoring based on client count

### 4. **Core Trade-offs**
- **WebSockets vs SSE**: WS = bidirectional, SSE = simpler, auto-reconnect
- **Polling vs inotify**: Polling = simple & portable, inotify = efficient but OS-specific

## Minimal Solution Structure

```
Total: ~150 lines of code

1. get_last_n_lines()     # 20 lines - Efficient file reading
2. LogMonitor class       # 50 lines - File watching + broadcasting
3. WebSocket handler      # 20 lines - Client connections
4. HTML/JS client        # 30 lines - Display updates
5. Main server setup     # 30 lines - FastAPI/WebSocket server
```

## What to Code in Interview

If asked to implement in 30-45 minutes, focus on:

1. **Core algorithm** for reading last N lines (must be efficient)
2. **File monitoring loop** with position tracking  
3. **Simple WebSocket echo** to show real-time capability
4. **Explain trade-offs** rather than implement everything

## Testing Commands

```bash
# Generate test log file
echo "Line 1" > test.log
for i in {2..100}; do echo "Line $i" >> test.log; done

# Test with continuous writes
while true; do 
    echo "New log entry $(date)" >> test.log
    sleep 1
done
```

## Common Interview Questions

1. **How handle GB-sized files?**
   - Read from end using seek(), not entire file

2. **How ensure real-time?**
   - WebSocket push, not polling from client

3. **How handle multiple clients?**
   - Broadcast pattern, single read multiple send

4. **What about file rotation?**
   - Detect inode change, reset position

5. **How optimize further?**
   - Use inotify/kqueue for OS-level file watching
   - Implement backpressure for slow clients
   - Add caching layer for initial lines
