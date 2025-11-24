"""
Whiteboard version - Absolute minimum for interview (60 lines)
This demonstrates all core concepts in simplest form
"""
import asyncio
import websockets
import json

# CORE CONCEPT 1: Efficient last N lines from large file
def tail(file, n=10):
    """Read last n lines without loading entire file"""
    import os
    with open(file, 'rb') as f:
        f.seek(0, os.SEEK_END)  # Go to end
        end = f.tell()
        
        # Read backwards in 1KB chunks
        lines = []
        data = b''
        while len(lines) < n and end > 0:
            size = min(1024, end)
            end -= size
            f.seek(end)
            chunk = f.read(size)
            data = chunk + data
            lines = data.decode('utf-8', 'ignore').splitlines()
        
        return lines[-n:] if len(lines) > n else lines

# CORE CONCEPT 2: Monitor file and stream updates
class LogWatcher:
    def __init__(self, file):
        self.file = file
        self.clients = set()
        self.pos = 0
        
        # Start at end of file
        with open(file, 'r') as f:
            f.seek(0, 2)  # SEEK_END
            self.pos = f.tell()
    
    async def monitor(self):
        """Poll file for new content"""
        while self.clients:  # Run while clients exist
            with open(self.file, 'r') as f:
                f.seek(self.pos)
                new = f.read()
                self.pos = f.tell()
                
                if new:
                    # Broadcast to all clients
                    msg = json.dumps({"data": new})
                    await asyncio.gather(*[
                        c.send(msg) for c in self.clients
                    ], return_exceptions=True)
            
            await asyncio.sleep(0.1)  # Poll interval
    
    async def handle(self, ws, path):
        # Send last 10 lines on connect
        await ws.send(json.dumps({"data": '\n'.join(tail(self.file))}))
        
        # Track client
        self.clients.add(ws)
        if len(self.clients) == 1:  # First client
            asyncio.create_task(self.monitor())
        
        try:
            await ws.wait_closed()
        finally:
            self.clients.remove(ws)

# Run server
watcher = LogWatcher("test.log")
start_server = websockets.serve(watcher.handle, "localhost", 8765)
asyncio.get_event_loop().run_until_complete(start_server)
asyncio.get_event_loop().run_forever()
