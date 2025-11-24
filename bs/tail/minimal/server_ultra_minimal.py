"""
Ultra-minimal log watcher - Pure WebSocket version (no framework)
Perfect for interviews - ~100 lines total
"""
import asyncio
import websockets
import json
import os

def get_last_n_lines(filepath, n=10):
    """Efficiently read last n lines from file"""
    with open(filepath, 'rb') as f:
        # Start from end
        f.seek(0, os.SEEK_END)
        file_size = f.tell()
        
        # Read backwards to find n lines
        lines = []
        buffer = b""
        chunk_size = min(1024, file_size)
        
        while len(lines) < n and file_size > 0:
            # Read chunk from end
            start = max(0, file_size - chunk_size)
            f.seek(start)
            chunk = f.read(min(chunk_size, file_size))
            file_size = start
            
            # Find lines in chunk
            buffer = chunk + buffer
            while b'\n' in buffer and len(lines) < n:
                i = buffer.rfind(b'\n')
                line = buffer[i+1:].decode('utf-8', 'ignore').strip()
                if line:
                    lines.insert(0, line)
                buffer = buffer[:i]
        
        return lines[-n:] if len(lines) > n else lines

class LogWatcher:
    def __init__(self, filepath):
        self.filepath = filepath
        self.clients = set()
        self.file_pos = 0
        
        # Initialize file position
        if os.path.exists(filepath):
            with open(filepath, 'r') as f:
                f.seek(0, os.SEEK_END)
                self.file_pos = f.tell()
    
    async def watch_file(self):
        """Monitor file for changes"""
        while self.clients:  # Run while clients connected
            try:
                with open(self.filepath, 'r') as f:
                    f.seek(self.file_pos)
                    new_lines = []
                    for line in f:
                        if line.strip():
                            new_lines.append(line.strip())
                    self.file_pos = f.tell()
                    
                    # Broadcast new lines
                    if new_lines:
                        message = json.dumps({"lines": new_lines})
                        await asyncio.gather(*[
                            client.send(message) for client in self.clients
                        ], return_exceptions=True)
            except:
                pass
            await asyncio.sleep(0.1)  # Poll interval
    
    async def handle_client(self, websocket, path):
        """Handle new WebSocket connection"""
        # Add client
        self.clients.add(websocket)
        
        # Send last 10 lines
        try:
            lines = get_last_n_lines(self.filepath, 10)
            await websocket.send(json.dumps({"lines": lines}))
            
            # Start monitoring if first client
            if len(self.clients) == 1:
                asyncio.create_task(self.watch_file())
            
            # Keep connection alive
            async for message in websocket:
                pass  # Just receive to detect disconnect
                
        except websockets.exceptions.ConnectionClosed:
            pass
        finally:
            self.clients.remove(websocket)

# HTML client (save as client.html)
HTML_CLIENT = """
<!DOCTYPE html>
<html>
<head>
    <title>Log Viewer</title>
    <style>
        body { font-family: monospace; background: #222; color: #fff; }
        #logs { background: #111; padding: 10px; height: 500px; overflow-y: auto; }
        .line { padding: 2px; }
    </style>
</head>
<body>
    <h3>Real-time Log Viewer</h3>
    <div id="logs"></div>
    <script>
        const ws = new WebSocket('ws://localhost:8765');
        const logs = document.getElementById('logs');
        
        ws.onmessage = (e) => {
            const data = JSON.parse(e.data);
            data.lines.forEach(line => {
                const div = document.createElement('div');
                div.className = 'line';
                div.textContent = line;
                logs.appendChild(div);
            });
            logs.scrollTop = logs.scrollHeight;
        };
    </script>
</body>
</html>
"""

# Save HTML file
with open('minimal_client.html', 'w') as f:
    f.write(HTML_CLIENT)

# Run server
if __name__ == "__main__":
    watcher = LogWatcher("test.log")
    print("Server running on ws://localhost:8765")
    print("Open minimal_client.html in browser")
    
    start_server = websockets.serve(watcher.handle_client, "localhost", 8765)
    asyncio.get_event_loop().run_until_complete(start_server)
    asyncio.get_event_loop().run_forever()
