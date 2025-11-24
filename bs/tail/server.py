"""
Log Watching Server using FastAPI and WebSockets
Implements a tail -f like functionality for monitoring log files
"""
import asyncio
import os
import json
from typing import Set, List
from pathlib import Path
from datetime import datetime

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles


class LogFileReader:
    """Handles efficient reading of log files, especially for large files"""
    
    def __init__(self, file_path: str, chunk_size: int = 8192):
        self.file_path = file_path
        self.chunk_size = chunk_size
        
    def get_last_n_lines(self, n: int = 10) -> List[str]:
        """
        Efficiently get last n lines from a file without reading entire file.
        Optimized for large files by reading from the end.
        """
        lines = []
        
        try:
            with open(self.file_path, 'rb') as file:
                # Move to end of file
                file.seek(0, os.SEEK_END)
                file_length = file.tell()
                
                if file_length == 0:
                    return []
                
                # Start reading chunks from end
                remaining_size = file_length
                buffer = bytearray()
                
                while len(lines) < n and remaining_size > 0:
                    # Determine chunk size to read
                    chunk_size = min(self.chunk_size, remaining_size)
                    
                    # Move backwards and read chunk
                    remaining_size -= chunk_size
                    file.seek(remaining_size)
                    chunk = file.read(chunk_size)
                    
                    # Prepend chunk to buffer
                    buffer = chunk + buffer
                    
                    # Process complete lines from buffer
                    while b'\n' in buffer:
                        line_end = buffer.rfind(b'\n')
                        if line_end != -1:
                            # Extract line
                            line = buffer[line_end + 1:]
                            buffer = buffer[:line_end]
                            
                            if line:  # Skip empty lines
                                try:
                                    lines.insert(0, line.decode('utf-8', errors='ignore').rstrip())
                                    if len(lines) >= n:
                                        break
                                except:
                                    pass
                
                # Handle any remaining data in buffer
                if buffer and len(lines) < n:
                    try:
                        line = buffer.decode('utf-8', errors='ignore').rstrip()
                        if line:
                            lines.insert(0, line)
                    except:
                        pass
                
        except FileNotFoundError:
            return []
        except Exception as e:
            print(f"Error reading file: {e}")
            return []
        
        # Return only the last n lines
        return lines[-n:] if len(lines) > n else lines


class LogFileMonitor:
    """Monitors log file for changes and notifies subscribers"""
    
    def __init__(self, file_path: str, poll_interval: float = 0.1):
        self.file_path = file_path
        self.poll_interval = poll_interval
        self.file_position = 0
        self.subscribers: Set[WebSocket] = set()
        self.reader = LogFileReader(file_path)
        self.monitoring_task = None
        self._initialize_position()
    
    def _initialize_position(self):
        """Initialize file position to end of file"""
        try:
            if os.path.exists(self.file_path):
                with open(self.file_path, 'r') as f:
                    f.seek(0, os.SEEK_END)
                    self.file_position = f.tell()
        except Exception as e:
            print(f"Error initializing file position: {e}")
            self.file_position = 0
    
    async def start_monitoring(self):
        """Start monitoring the log file for changes"""
        if self.monitoring_task is None:
            self.monitoring_task = asyncio.create_task(self._monitor_file())
    
    async def stop_monitoring(self):
        """Stop monitoring the log file"""
        if self.monitoring_task:
            self.monitoring_task.cancel()
            try:
                await self.monitoring_task
            except asyncio.CancelledError:
                pass
            self.monitoring_task = None
    
    async def _monitor_file(self):
        """Main monitoring loop"""
        while True:
            try:
                await self._check_for_updates()
                await asyncio.sleep(self.poll_interval)
            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"Error in monitoring loop: {e}")
                await asyncio.sleep(self.poll_interval)
    
    async def _check_for_updates(self):
        """Check if file has new content and broadcast to subscribers"""
        try:
            # Check if file exists
            if not os.path.exists(self.file_path):
                return
            
            with open(self.file_path, 'r') as f:
                # Move to last known position
                f.seek(self.file_position)
                
                # Read new lines
                new_lines = []
                for line in f:
                    line = line.rstrip()
                    if line:  # Skip empty lines
                        new_lines.append(line)
                
                # Update position
                self.file_position = f.tell()
                
                # Broadcast new lines to all subscribers
                if new_lines and self.subscribers:
                    message = {
                        "type": "update",
                        "lines": new_lines,
                        "timestamp": datetime.now().isoformat()
                    }
                    await self._broadcast(json.dumps(message))
                    
        except Exception as e:
            print(f"Error checking for updates: {e}")
    
    async def _broadcast(self, message: str):
        """Broadcast message to all connected clients"""
        disconnected = set()
        for websocket in self.subscribers:
            try:
                await websocket.send_text(message)
            except:
                disconnected.add(websocket)
        
        # Remove disconnected clients
        self.subscribers -= disconnected
    
    async def add_subscriber(self, websocket: WebSocket):
        """Add a new subscriber"""
        self.subscribers.add(websocket)
        
        # Send initial data (last 10 lines)
        initial_lines = self.reader.get_last_n_lines(10)
        if initial_lines:
            message = {
                "type": "initial",
                "lines": initial_lines,
                "timestamp": datetime.now().isoformat()
            }
            await websocket.send_text(json.dumps(message))
        
        # Start monitoring if this is the first subscriber
        if len(self.subscribers) == 1:
            await self.start_monitoring()
    
    def remove_subscriber(self, websocket: WebSocket):
        """Remove a subscriber"""
        self.subscribers.discard(websocket)
        
        # Stop monitoring if no subscribers left
        if len(self.subscribers) == 0:
            asyncio.create_task(self.stop_monitoring())


# Initialize FastAPI app
app = FastAPI(title="Log Watcher")

# Configuration
LOG_FILE_PATH = os.getenv("LOG_FILE_PATH", "test.log")
monitor = LogFileMonitor(LOG_FILE_PATH)


@app.on_event("startup")
async def startup_event():
    """Initialize the application"""
    print(f"Starting log monitor for file: {LOG_FILE_PATH}")
    if not os.path.exists(LOG_FILE_PATH):
        print(f"Warning: Log file {LOG_FILE_PATH} does not exist yet")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    await monitor.stop_monitoring()


@app.get("/")
async def root():
    """Serve the main HTML page"""
    with open("client.html", "r") as f:
        html_content = f.read()
    return HTMLResponse(content=html_content)


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time log streaming"""
    await websocket.accept()
    
    try:
        # Add this client as a subscriber
        await monitor.add_subscriber(websocket)
        
        # Keep connection alive and handle any client messages
        while True:
            # Wait for any message from client (mainly for ping/pong)
            data = await websocket.receive_text()
            
            # Handle ping messages to keep connection alive
            if data == "ping":
                await websocket.send_text(json.dumps({"type": "pong"}))
                
    except WebSocketDisconnect:
        pass
    except Exception as e:
        print(f"WebSocket error: {e}")
    finally:
        # Remove subscriber on disconnect
        monitor.remove_subscriber(websocket)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
