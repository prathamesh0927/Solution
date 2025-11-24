"""
Ultra-minimal WebSocket log tail server - Interview whiteboard version
"""
import asyncio
import json
from fastapi import FastAPI, WebSocket
from fastapi.responses import StreamingResponse

app = FastAPI()
clients = set()
file_pos = 0

def get_last_n_lines(filepath, n=10):
    """Read last n lines without loading entire file"""
    try:
        with open(filepath, 'rb') as f:
            f.seek(0, 2)
            file_size = f.tell()
            
            chunk_size = 1024
            if file_size < chunk_size:
                chunk_size = file_size
            
            all_lines = []
            bytes_left = file_size
            
            while len(all_lines) < n and bytes_left > 0:
                if bytes_left < chunk_size:
                    bytes_to_read = bytes_left
                else:
                    bytes_to_read = chunk_size
                    
                bytes_left = bytes_left - bytes_to_read
                f.seek(bytes_left)
                
                chunk_bytes = f.read(bytes_to_read)
                chunk_text = chunk_bytes.decode('utf-8', 'ignore')
                
                lines_in_chunk = chunk_text.splitlines()
                
                all_lines = lines_in_chunk + all_lines
                
                if len(all_lines) >= n:
                    last_n_lines = all_lines[-n:]
                    return last_n_lines
            
            return all_lines
    except:
        return []

@app.websocket("/logs")
async def websocket_endpoint(ws: WebSocket):
    global file_pos
    await ws.accept()
    clients.add(ws)
    
    try:
        lines = get_last_n_lines("test.log", 10)
        await ws.send_text(json.dumps({"lines": lines}))
        
        with open("test.log", 'r') as f:
            f.seek(0, 2)
            file_pos = f.tell()
    except:
        pass
    
    if len(clients) == 1:
        asyncio.create_task(monitor())
    
    try:
        while True:
            await ws.receive_text()
    except:
        clients.discard(ws)

async def monitor():
    global file_pos
    while clients:
        try:
            with open("test.log", 'r') as f:
                f.seek(file_pos)
                
                new_lines = []
                for line in f:
                    line = line.strip()
                    if line:
                        new_lines.append(line)
                
                file_pos = f.tell()
                
                if new_lines:
                    message = {"lines": new_lines}
                    message_text = json.dumps(message)
                    
                    disconnected_clients = []
                    for client in clients:
                        try:
                            await client.send_text(message_text)
                        except:
                            disconnected_clients.append(client)
                    
                    for client in disconnected_clients:
                        clients.discard(client)
        except Exception as e:
            print(f"Monitor error: {e}")
        await asyncio.sleep(0.1)

@app.get("/sse/logs")
async def sse_logs():
    """Server-Sent Events endpoint for log streaming"""
    async def event_generator():
        # Send initial lines
        try:
            lines = get_last_n_lines("test.log", 10)
            if lines:
                data = json.dumps({"lines": lines})
                yield f"data: {data}\n\n"
        except Exception as e:
            print(f"SSE initial read error: {e}")
        
        # Track file position
        try:
            with open("test.log", 'r') as f:
                f.seek(0, 2)
                current_pos = f.tell()
        except:
            current_pos = 0
        
        # Monitor for new lines
        while True:
            try:
                with open("test.log", 'r') as f:
                    f.seek(current_pos)
                    new_lines = []
                    
                    for line in f:
                        line = line.strip()
                        if line:
                            new_lines.append(line)
                    
                    current_pos = f.tell()
                    
                    if new_lines:
                        data = json.dumps({"lines": new_lines})
                        yield f"data: {data}\n\n"
                        
            except Exception as e:
                print(f"SSE monitor error: {e}")
                yield f"event: error\ndata: {json.dumps({'error': str(e)})}\n\n"
            
            await asyncio.sleep(0.1)
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, port=8000)

# while true; do echo "Log $(date)" >> test.log; sleep 1; done