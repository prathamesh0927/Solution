# Interview Cheat Sheet - Log Watcher (`tail -f`)

## 🎯 Core Algorithm - Must Know!

### Efficient Last N Lines (This is KEY!)
```python
def get_last_n_lines(filepath, n=10):
    """
    Read last n lines from potentially huge file
    Complexity: O(n) NOT O(file_size)
    """
    with open(filepath, 'rb') as f:
        # CRITICAL: Seek to end, don't read whole file!
        f.seek(0, os.SEEK_END)  
        file_size = f.tell()
        
        lines = []
        buffer = b""
        chunk_size = 1024
        
        # Read backwards chunk by chunk
        while len(lines) < n and file_size > 0:
            # Calculate chunk to read
            chunk_size = min(chunk_size, file_size)
            file_size -= chunk_size
            
            # Seek and read chunk
            f.seek(file_size)
            chunk = f.read(chunk_size)
            
            # Process lines in chunk
            buffer = chunk + buffer
            lines = buffer.decode().splitlines()
            
        return lines[-n:]
```

## 📊 Essential Components

### 1. File Monitoring (15 lines)
```python
class FileMonitor:
    def __init__(self, filepath):
        self.filepath = filepath
        self.position = 0  # Track where we left off
        
    async def watch(self):
        while True:
            with open(self.filepath, 'r') as f:
                f.seek(self.position)  # Go to last position
                new_data = f.read()    # Read only new content
                self.position = f.tell()  # Update position
                
                if new_data:
                    yield new_data
            
            await asyncio.sleep(0.1)  # Poll interval
```

### 2. WebSocket Streaming (10 lines)
```python
async def handle_client(websocket):
    # Send initial data
    last_lines = get_last_n_lines("log.txt", 10)
    await websocket.send(json.dumps(last_lines))
    
    # Stream updates
    async for update in monitor.watch():
        await websocket.send(json.dumps(update))
```

## 🔑 Key Interview Points

### Must Explain:
1. **Why seek() from end?** - Avoid loading entire GB file
2. **Why track position?** - Only send new content, not repeat
3. **Why WebSocket?** - Server pushes updates (real-time)
4. **Complexity?** - O(n) for n lines, NOT O(file_size)

### Common Gotchas:
- ❌ Reading entire file: `f.read().splitlines()[-n:]`  
- ❌ Re-sending entire file on each update
- ❌ Client polling instead of server push
- ❌ Not handling multiple clients

## 💡 Optimization Topics

If asked "how to improve?":

1. **File watching**: Use `inotify` (Linux) or `kqueue` (Mac) instead of polling
2. **Buffering**: Batch updates before sending  
3. **Compression**: Gzip for large logs
4. **Caching**: Cache last N lines in memory
5. **Backpressure**: Handle slow clients

## 🎮 Quick Demo

```bash
# 1. Create test file
echo "Line 1" > test.log

# 2. Run server (in background)
python3 server_minimal.py &

# 3. Append to file
echo "New line" >> test.log

# Client sees update immediately!
```

## ⏱️ Time Breakdown (45 min interview)

- 5 min: Explain approach
- 15 min: Code `get_last_n_lines()` 
- 10 min: Code file monitoring
- 10 min: Code WebSocket handler
- 5 min: Discuss optimizations

## 📝 Minimal Pseudocode (If short on time)

```
FUNCTION tail_n_lines(file, n):
    SEEK to end of file
    WHILE lines_found < n AND not at start:
        READ chunk backwards
        EXTRACT lines from chunk
    RETURN last n lines

FUNCTION monitor_file():
    position = end_of_file
    WHILE true:
        SEEK to position
        new_content = READ from position
        position = current_position
        BROADCAST new_content to all clients
        SLEEP 0.1 seconds

FUNCTION handle_websocket(client):
    SEND tail_n_lines(file, 10) to client
    ADD client to client_list
    START monitor_file if first client
```

## 🚀 Complete Minimal Solution (50 lines)

```python
import asyncio, websockets, json, os

def tail(file, n=10):
    with open(file, 'rb') as f:
        f.seek(0, 2)  # End
        end = f.tell()
        lines, data = [], b''
        while len(lines) < n and end > 0:
            size = min(1024, end)
            end -= size
            f.seek(end)
            data = f.read(size) + data
            lines = data.decode().splitlines()
        return lines[-n:]

class Monitor:
    def __init__(self, file):
        self.file, self.clients, self.pos = file, set(), 0
        with open(file) as f:
            f.seek(0, 2)
            self.pos = f.tell()
    
    async def watch(self):
        while self.clients:
            with open(self.file) as f:
                f.seek(self.pos)
                new = f.read()
                self.pos = f.tell()
                if new:
                    await asyncio.gather(*[
                        c.send(json.dumps({'data': new})) 
                        for c in self.clients
                    ], return_exceptions=True)
            await asyncio.sleep(0.1)
    
    async def handle(self, ws, _):
        await ws.send(json.dumps({'data': '\n'.join(tail(self.file))}))
        self.clients.add(ws)
        if len(self.clients) == 1:
            asyncio.create_task(self.watch())
        try: await ws.wait_closed()
        finally: self.clients.remove(ws)

# Run
m = Monitor("test.log")
asyncio.run(websockets.serve(m.handle, "localhost", 8765))
