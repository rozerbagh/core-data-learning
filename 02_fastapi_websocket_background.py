import asyncio
import json
import time
from contextlib import suppress
from typing import Dict

from fastapi import WebSocket, WebSocketDisconnect

from common_fastapi import create_app


app = create_app(title="Async WebSocket + Background Task Demo")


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

    async def broadcast(self, message: dict):
        async with self.lock:
            items = list(self.connections.items())

        dead = []
        for client_id, ws in items:
            try:
                await ws.send_text(json.dumps(message))
            except Exception:
                dead.append(client_id)

        for client_id in dead:
            await self.disconnect(client_id)


manager = ConnectionManager()


async def ticker_loop(stop_event: asyncio.Event):
    tick = 0
    while not stop_event.is_set():
        await manager.broadcast({"type": "tick", "tick": tick, "ts": time.time()})
        tick += 1
        await asyncio.sleep(1.0)


@app.on_event("startup")
async def startup_event():
    app.state.stop_event = asyncio.Event()
    app.state.ticker_task = asyncio.create_task(ticker_loop(app.state.stop_event))


@app.on_event("shutdown")
async def shutdown_event():
    app.state.stop_event.set()
    app.state.ticker_task.cancel()
    with suppress(asyncio.CancelledError):
        await app.state.ticker_task


@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await manager.connect(client_id, websocket)
    try:
        while True:
            incoming = await websocket.receive_text()
            await websocket.send_text(
                json.dumps(
                    {
                        "type": "echo",
                        "client": client_id,
                        "received": incoming,
                        "ts": time.time(),
                    }
                )
            )
    except WebSocketDisconnect:
        await manager.disconnect(client_id)
