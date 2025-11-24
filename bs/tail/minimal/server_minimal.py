"""
Minimal Log Watcher Server - Interview Version
Essential functionality only: tail -f with WebSocket streaming
"""
import os
import asyncio
import json
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware

class LogReader:
    """Efficiently read last N lines from large files"""
    
    @staticmethod
    def get_last_lines(filepath, n=10, chunk_size=1024):
        """Read last n lines without loading entire file"""
        try:
            with open(filepath, 'rb') as f:
                # Seek to end
                f.seek(0, os.SEEK_END)
                file_size = f.tell()
                
                # Read chunks from end until we have n lines
                lines = []
                remaining = file_size
                buffer = b""
                
                while len(lines) < n and remaining > 0:
                    # Read chunk
                    chunk_size = min(chunk_size, remaining)
                    remaining -= chunk_size
                    f.seek(remaining)
                    chunk = f.read(chunk_size)
                    
                    # Process chunk
                    buffer = chunk + buffer
                    while b'\n' in buffer:
                        line_end = buffer.rfind(b'\n')
                        line = buffer[line_end + 1:].decode('utf-8', 'ignore').strip()
                        if line:
                            lines.insert(0, line)
                            if len(lines) >= n:
                                break
                        buffer = buffer[:line_end]
                
                return lines[-n:]
        except:
            return []


class LogMonitor:
    """Monitor log file and broadcast updates"""
    
    def __init__(self, filepath):
        self.filepath = filepath
        self.position = 0
        self.clients = set()
        self.running = False
        self._init_position()
    
    def _init_position(self):
        """Set initial file position to end"""
        try:
            with open(self.filepath, 'r') as f:
                f.seek(0, os.SEEK_END)
                self.position = f.tell()
        except:
            self.position = 0
    
    async def monitor_file(self):
        """Check file for new content periodically"""
        self.running = True
        while self.running and self.clients:
            try:
                with open(self.filepath, 'r') as f:
                    f.seek(self.position)
                    new_lines = [line.strip() for line in f if line.strip()]
                    self.position = f.tell()
                    
                    if new_lines:
                        await self.broadcast({"type": "update", "lines": new_lines})
            except:
                pass
            await asyncio.sleep(0.1)  # Poll interval
    
    async def broadcast(self, message):
        """Send message to all connected clients"""
        disconnected = []
        for client in self.clients:
            try:
                await client.send_text(json.dumps(message))
            except:
                disconnected.append(client)
        
        for client in disconnected:
            self.clients.discard(client)
    
    async def add_client(self, websocket):
        """Add new client and send initial data"""
        self.clients.add(websocket)
        
        # Send last 10 lines
        lines = LogReader.get_last_lines(self.filepath, 10)
        await websocket.send_text(json.dumps({"type": "initial", "lines": lines}))
        
        # Start monitoring if first client
        if len(self.clients) == 1:
            asyncio.create_task(self.monitor_file())
    
    def remove_client(self, websocket):
        """Remove disconnected client"""
        self.clients.discard(websocket)
        if not self.clients:
            self.running = False


# FastAPI app - WebSocket API only
app = FastAPI()

# Add CORS middleware to allow connections from different origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for WebSocket connections
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

monitor = LogMonitor("test.log")

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for streaming logs"""
    await websocket.accept()
    await monitor.add_client(websocket)
    
    try:
        while True:
            await websocket.receive_text()  # Keep connection alive
    except:
        pass
    finally:
        monitor.remove_client(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
