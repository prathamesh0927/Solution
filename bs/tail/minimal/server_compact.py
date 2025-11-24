"""
Compact WebSocket tail server - Perfect for interviews
Handles GB/TB files efficiently
"""
import asyncio, json
from fastapi import FastAPI, WebSocket

app = FastAPI()
clients = set()
pos = 0

def tail(f, n=10):
    """Get last n lines without loading entire file"""
    f.seek(0, 2)
    end = f.tell()
    lines, buf = [], b""
    left = end
    
    while len(lines) < n and left > 0:
        size = min(1024, left)
        left -= size
        f.seek(left)
        buf = f.read(size) + buf
        lines = buf.splitlines()
        if len(lines) > n:
            return [l.decode('utf-8','ignore') for l in lines[-n:]]
    return [l.decode('utf-8','ignore') for l in lines]

@app.websocket("/ws")
async def ws_handler(ws: WebSocket):
    global pos
    await ws.accept()
    clients.add(ws)
    
    # Send last 10 lines
    try:
        with open("test.log", 'rb') as f:
            await ws.send_text(json.dumps({"lines": tail(f, 10)}))
        with open("test.log", 'r') as f:
            f.seek(0, 2)
            pos = f.tell()
    except: pass
    
    if len(clients) == 1:
        asyncio.create_task(watch())
    
    try:
        while True: await ws.receive_text()
    except:
        clients.discard(ws)

async def watch():
    global pos
    while clients:
        try:
            with open("test.log", 'r') as f:
                f.seek(pos)
                new = [l.strip() for l in f if l.strip()]
                pos = f.tell()
                if new:
                    msg = json.dumps({"lines": new})
                    for c in list(clients):
                        try: await c.send_text(msg)
                        except: clients.discard(c)
        except: pass
        await asyncio.sleep(0.1)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, port=8000)
