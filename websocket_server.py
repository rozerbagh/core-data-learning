"""Minimal entrypoint that exposes a shared FastAPI app instance."""

from common_fastapi import app
import asyncio
import json
import time
from contextlib import suppress
from typing import Dict

from fastapi import WebSocket, WebSocketDisconnect

class ConnectionManager:
    def __init__(self):
        self.connections: Dict[str, WebSocket] = {}
        self.lock = asyncio.Lock()

    async def connect(self, client_id: str, websocket: WebSocket):
        await websocket.accept()
        async with self.lock:
            self.connections[client_id] = websocket

    async def disconnect(self, client_id: str):
        async with self.lock:
            self.connections.pop(client_id, None)

    async def broadcast(self, payload: dict):
        async with self.lock:
            items = list(self.connections.items())

        dead = []
        for client_id, ws in items:
            try:
                await ws.send_text(json.dumps(payload))
            except Exception:
                dead.append(client_id)

        for client_id in dead:
            await self.disconnect(client_id)


manager = ConnectionManager()

@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await manager.connect(client_id, websocket)

    try:
        while True:
            data = await websocket.receive_text()
            print(data)

            # Echo back
            await websocket.send_text(f"Received: {data}")

            # Or broadcast to all clients
            await manager.broadcast({"client": client_id, "message": data})

    except WebSocketDisconnect:
        await manager.disconnect(client_id)