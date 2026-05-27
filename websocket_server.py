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

@app.on_event("startup")
async def startup_event():
    app.state.stop_event = asyncio.Event()
    app.state.ticker_task = asyncio.create_task(ticker_loop(app.state.stop_event))