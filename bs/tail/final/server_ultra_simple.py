"""
Ultra-minimal WebSocket log tail server - Interview whiteboard version
"""
import asyncio
import json
from fastapi import FastAPI, WebSocket

app = FastAPI()
clients = set()
file_pos = 0

def get_last_n_lines(filepath, n=10):
    try:
        with open(filepath, 'rb') as f:
            f.seek(0, 2)
            file_size = f.tell()
            
            chunk_size = 1024
            if file_size < chunk_size:
                chunk_size = file_size
            
            all_lines = []
            bytes_left = file_size
            partial_line = ''
            
            while len(all_lines) < n and bytes_left > 0:
                if bytes_left < chunk_size:
                    bytes_to_read = bytes_left
                else:
                    bytes_to_read = chunk_size
                    
                bytes_left = bytes_left - bytes_to_read
                f.seek(bytes_left)
                
                chunk_bytes = f.read(bytes_to_read)
                chunk_text = chunk_bytes.decode('utf-8', 'ignore')
                
                # Combine with any partial line from previous iteration
                chunk_text = chunk_text + partial_line
                
                # Split into lines
                lines = chunk_text.splitlines()
                
                # If we're not at the beginning of file, first line might be partial
                if bytes_left > 0 and lines:
                    partial_line = lines[0]
                    lines = lines[1:]
                else:
                    partial_line = ''
                
                # Filter out blank lines
                lines_in_chunk = [line for line in lines if line.strip()]
                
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

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, port=8000)

# while true; do echo "Log $(date)" >> test.log; sleep 1; done