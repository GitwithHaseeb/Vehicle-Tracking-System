import json
from collections.abc import Iterable

from fastapi import WebSocket


class WebSocketManager:
    def __init__(self) -> None:
        self._connections: set[WebSocket] = set()

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self._connections.add(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        self._connections.discard(websocket)

    async def send_json(self, message: dict, websocket: WebSocket) -> None:
        await websocket.send_text(json.dumps(message, default=str))

    async def broadcast(self, message: dict) -> None:
        if not self._connections:
            return
        dead: list[WebSocket] = []
        for ws in self._connections:
            try:
                await ws.send_text(json.dumps(message, default=str))
            except RuntimeError:
                dead.append(ws)
        for ws in dead:
            self.disconnect(ws)

    @property
    def connections(self) -> Iterable[WebSocket]:
        return self._connections
