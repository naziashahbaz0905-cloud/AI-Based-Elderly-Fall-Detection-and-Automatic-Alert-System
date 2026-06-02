from __future__ import annotations

import asyncio
import logging
from typing import Any

from fastapi import WebSocket
from starlette.websockets import WebSocketDisconnect

logger = logging.getLogger(__name__)


class WebSocketManager:
    def __init__(self) -> None:
        self._alert_clients: set[WebSocket] = set()
        self._status_clients: set[WebSocket] = set()
        self._loop: asyncio.AbstractEventLoop | None = None

    def bind_loop(self, loop: asyncio.AbstractEventLoop) -> None:
        self._loop = loop

    async def connect_alert(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self._alert_clients.add(websocket)

    async def connect_status(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self._status_clients.add(websocket)

    def disconnect_alert(self, websocket: WebSocket) -> None:
        self._alert_clients.discard(websocket)

    def disconnect_status(self, websocket: WebSocket) -> None:
        self._status_clients.discard(websocket)

    async def broadcast_alert(self, payload: dict[str, Any]) -> None:
        await self._broadcast(self._alert_clients, payload)

    async def broadcast_status(self, payload: dict[str, Any]) -> None:
        await self._broadcast(self._status_clients, payload)

    async def _broadcast(self, clients: set[WebSocket], payload: dict[str, Any]) -> None:
        stale: list[WebSocket] = []
        for ws in clients:
            try:
                await ws.send_json(payload)
            except WebSocketDisconnect:
                stale.append(ws)
            except Exception as exc:
                logger.warning('WebSocket broadcast failed: %s', exc)
                stale.append(ws)

        for ws in stale:
            clients.discard(ws)

    def push_alert_from_thread(self, payload: dict[str, Any]) -> None:
        self._push_from_thread(self.broadcast_alert, payload)

    def push_status_from_thread(self, payload: dict[str, Any]) -> None:
        self._push_from_thread(self.broadcast_status, payload)

    def _push_from_thread(self, broadcaster: Any, payload: dict[str, Any]) -> None:
        if self._loop is None:
            return

        def runner() -> None:
            asyncio.create_task(broadcaster(payload))

        self._loop.call_soon_threadsafe(runner)
