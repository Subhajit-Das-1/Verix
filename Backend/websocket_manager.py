from fastapi import WebSocket
from typing import Dict

class ConnectionManager:
    def __init__(self):
        # rooms = { room_id: { user_id: websocket_connection } }
        self.rooms: Dict[str, Dict[str, WebSocket]] = {}

    async def connect(self, websocket: WebSocket, room_id: str, user_id: str):
        await websocket.accept()
        if room_id not in self.rooms:
            self.rooms[room_id] = {}
        self.rooms[room_id][user_id] = websocket

    def disconnect(self, room_id: str, user_id: str):
        if room_id in self.rooms and user_id in self.rooms[room_id]:
            del self.rooms[room_id][user_id]
            if not self.rooms[room_id]:
                del self.rooms[room_id]

    async def broadcast_to_room(self, room_id: str, message: dict, exclude_user: str = None):
        """
        Broadcasts a JSON message to all users in the room.
        If exclude_user is set, that user escapes the broadcast.
        """
        if room_id in self.rooms:
            for uid, ws in self.rooms[room_id].items():
                if uid != exclude_user:
                    try:
                        await ws.send_json(message)
                    except Exception:
                        pass

manager = ConnectionManager()
