"""
Minimal WebSocket Log Streaming Server - Interview Version
"""
import asyncio
import json
from fastapi import FastAPI, WebSocket

class LogWatcher:
    def __init__(self, filepath):
        self.filepath = filepath
        self.clients = set()
        self.position = 0
        # Set initial position to end of file
        try:
            with open(filepath, 'r') as f:
                f.seek(0, 2)  # Seek to end
                self.position = f.tell()
        except:
            pass
    
    def get_last_lines(self, n=10):
        """Get last n lines from file"""
        lines = []
        try:
            with open(self.filepath, 'r') as f:
                lines = f.readlines()[-n:]
        except:
            pass
        return [line.strip() for line in lines if line.strip()]
    
    async def watch_file(self):
        """Monitor file for new lines"""
        while self.clients:
            try:
                with open(self.filepath, 'r') as f:
                    f.seek(self.position)
                    new_lines = []
                    for line in f:
                        if line.strip():
                            new_lines.append(line.strip())
                    self.position = f.tell()
                    
                    if new_lines:
                        message = {"lines": new_lines}
                        # Send to all clients
                        disconnected = []
                        for ws in self.clients:
                            try:
                                await ws.send_text(json.dumps(message))
                            except:
                                disconnected.append(ws)
                        # Remove disconnected clients
                        for ws in disconnected:
                            self.clients.discard(ws)
            except:
                pass
            await asyncio.sleep(0.1)
    
    async def add_client(self, websocket):
        """Add new client and send initial data"""
        self.clients.add(websocket)
        
        # Send last 10 lines
        initial_lines = self.get_last_lines(10)
        await websocket.send_text(json.dumps({"lines": initial_lines}))
        
        # Start watching if first client
        if len(self.clients) == 1:
            asyncio.create_task(self.watch_file())
    
    def remove_client(self, websocket):
        self.clients.discard(websocket)

# Create app and log watcher
app = FastAPI()
watcher = LogWatcher("test.log")

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    await watcher.add_client(websocket)
    
    try:
        while True:
            # Keep connection alive
            await websocket.receive_text()
    except:
        pass
    finally:
        watcher.remove_client(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
