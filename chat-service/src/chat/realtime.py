import uuid
from collections import defaultdict

from fastapi import WebSocket


class ConnectionManager:
    def __init__(self) -> None:
        self._connections: dict[uuid.UUID, set[WebSocket]] = defaultdict(set)

    def add(self, user_id: uuid.UUID, ws: WebSocket) -> None:
        self._connections[user_id].add(ws)

    def remove(self, user_id: uuid.UUID, ws: WebSocket) -> None:
        conns = self._connections.get(user_id)
        if conns:
            conns.discard(ws)
            if not conns:
                del self._connections[user_id]

    async def send_to(self, user_id: uuid.UUID, payload: dict) -> None:
        for ws in list(self._connections.get(user_id, ())):     # a user can have several devices
            try:
                await ws.send_json(payload)
            except Exception:
                self.remove(user_id, ws)                        # dead socket, drop it


manager = ConnectionManager()