"""
Raw WebSocket server using only websockets library - Interview version
Shows understanding of WebSocket protocol without framework
"""
import asyncio
import json
import websockets

clients = set()
file_pos = 0

async def handle_client(websocket, path):
    global file_pos
    clients.add(websocket)
    
    # Send last 10 lines
    try:
        with open("test.log", 'r') as f:
            lines = f.readlines()[-10:]
            await websocket.send(json.dumps({"lines": [l.strip() for l in lines]}))
            f.seek(0, 2)
            file_pos = f.tell()
    except:
        pass
    
    # Start monitor for first client
    if len(clients) == 1:
        asyncio.create_task(monitor_file())
    
    # Keep connection
    try:
        async for message in websocket:
            pass  # Just keep connection alive
    except:
        pass
    finally:
        clients.remove(websocket)

async def monitor_file():
    global file_pos
    while clients:
        try:
            with open("test.log", 'r') as f:
                f.seek(file_pos)
                lines = [l.strip() for l in f if l.strip()]
                file_pos = f.tell()
                
                if lines:
                    message = json.dumps({"lines": lines})
                    # Send to all, remove dead
                    await asyncio.gather(*[
                        c.send(message) for c in clients.copy()
                    ], return_exceptions=True)
        except:
            pass
        await asyncio.sleep(0.1)

# Start server
start_server = websockets.serve(handle_client, "localhost", 8000)
asyncio.get_event_loop().run_until_complete(start_server)
print("WebSocket server running on ws://localhost:8000")
asyncio.get_event_loop().run_forever()
