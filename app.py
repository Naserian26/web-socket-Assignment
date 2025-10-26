from flask import Flask, render_template
import asyncio
import websockets
import threading

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

# ---------------- WebSocket Handler ----------------
connected_clients = set()

async def ws_handler(websocket):
    # register client
    connected_clients.add(websocket)
    print("🔗 Client connected")
    try:
        async for message in websocket:
            print(f"📨 Received: {message}")
            # broadcast to all clients
            for client in connected_clients:
                if client != websocket:
                    await client.send(f"Someone says: {message}")
            await websocket.send(f"Server received: {message}")
    except websockets.ConnectionClosed:
        print("❌ Client disconnected")
    finally:
        connected_clients.remove(websocket)

async def ws_server():
    async with websockets.serve(ws_handler, "localhost", 8080):
        print("✅ WebSocket server running on ws://localhost:8080")
        await asyncio.Future()  # run forever

# ---------------- Run WebSocket in Background Thread ----------------
threading.Thread(target=lambda: asyncio.run(ws_server()), daemon=True).start()

# ---------------- Run Flask ----------------
if __name__ == "__main__":
    app.run(port=5000)
