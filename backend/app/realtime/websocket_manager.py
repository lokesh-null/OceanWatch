"""
OceanWatch — WebSocket Connection Manager

Manages real-time connections with room-based broadcasting.
"""

import json
import logging
from typing import Any, Dict, List, Optional, Set
from uuid import UUID

from fastapi import WebSocket

logger = logging.getLogger("oceanwatch.websocket")


class ConnectionManager:
    """
    Manages WebSocket connections with support for:
    - User-specific connections
    - Room-based broadcasting (by region, role, etc.)
    - Global broadcasts
    """

    def __init__(self):
        self._active_connections: Dict[str, WebSocket] = {}  # user_id -> ws
        self._rooms: Dict[str, Set[str]] = {}  # room_name -> set of user_ids

    async def connect(self, websocket: WebSocket, user_id: str):
        """Accept and register a new WebSocket connection."""
        await websocket.accept()
        self._active_connections[user_id] = websocket
        logger.info(f"WS connected: user={user_id} total={len(self._active_connections)}")

    def disconnect(self, user_id: str):
        """Remove a WebSocket connection."""
        self._active_connections.pop(user_id, None)
        # Remove from all rooms
        for room in self._rooms.values():
            room.discard(user_id)
        logger.info(f"WS disconnected: user={user_id}")

    def join_room(self, user_id: str, room: str):
        """Add user to a named room."""
        if room not in self._rooms:
            self._rooms[room] = set()
        self._rooms[room].add(user_id)

    def leave_room(self, user_id: str, room: str):
        """Remove user from a named room."""
        if room in self._rooms:
            self._rooms[room].discard(user_id)

    async def send_personal(self, user_id: str, message: Dict[str, Any]):
        """Send a message to a specific user."""
        ws = self._active_connections.get(user_id)
        if ws:
            try:
                await ws.send_json(message)
            except Exception:
                self.disconnect(user_id)

    async def broadcast(self, message: Dict[str, Any], exclude: Optional[str] = None):
        """Broadcast message to all connected users."""
        disconnected = []
        for uid, ws in self._active_connections.items():
            if uid == exclude:
                continue
            try:
                await ws.send_json(message)
            except Exception:
                disconnected.append(uid)
        for uid in disconnected:
            self.disconnect(uid)

    async def broadcast_to_room(
        self, room: str, message: Dict[str, Any], exclude: Optional[str] = None
    ):
        """Broadcast message to all users in a specific room."""
        user_ids = self._rooms.get(room, set())
        for uid in list(user_ids):
            if uid == exclude:
                continue
            await self.send_personal(uid, message)

    @property
    def active_count(self) -> int:
        return len(self._active_connections)


# Global singleton
ws_manager = ConnectionManager()
