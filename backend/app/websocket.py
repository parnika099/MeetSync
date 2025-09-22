from typing import Dict, List
from fastapi import WebSocket
import json
import logging

logger = logging.getLogger(__name__)

class WebSocketManager:
    def __init__(self):
        # Store connections by meeting_id
        self.meeting_connections: Dict[str, List[WebSocket]] = {}
        # Store global connections  
        self.global_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket, meeting_id: str):
        """Connect a websocket to a specific meeting"""
        await websocket.accept()
        
        if meeting_id not in self.meeting_connections:
            self.meeting_connections[meeting_id] = []
        
        self.meeting_connections[meeting_id].append(websocket)
        logger.info(f"WebSocket connected to meeting {meeting_id}")

    def disconnect(self, websocket: WebSocket, meeting_id: str):
        """Disconnect a websocket from a meeting"""
        if meeting_id in self.meeting_connections:
            if websocket in self.meeting_connections[meeting_id]:
                self.meeting_connections[meeting_id].remove(websocket)
                
            # Clean up empty meeting rooms
            if not self.meeting_connections[meeting_id]:
                del self.meeting_connections[meeting_id]
                
        logger.info(f"WebSocket disconnected from meeting {meeting_id}")

    async def connect_global(self, websocket: WebSocket):
        """Connect a websocket globally"""
        await websocket.accept()
        self.global_connections.append(websocket)
        logger.info("Global WebSocket connected")

    def disconnect_global(self, websocket: WebSocket):
        """Disconnect a global websocket"""
        if websocket in self.global_connections:
            self.global_connections.remove(websocket)
        logger.info("Global WebSocket disconnected")

    async def broadcast_to_meeting(self, meeting_id: str, message: str):
        """Broadcast message to all connections for a specific meeting"""
        if meeting_id not in self.meeting_connections:
            return

        disconnected = []
        for websocket in self.meeting_connections[meeting_id]:
            try:
                await websocket.send_text(message)
            except Exception as e:
                logger.warning(f"Error sending message to websocket: {e}")
                disconnected.append(websocket)

        # Remove disconnected sockets
        for websocket in disconnected:
            self.meeting_connections[meeting_id].remove(websocket)

    async def broadcast_global(self, message: str):
        """Broadcast message to all global connections"""
        disconnected = []
        for websocket in self.global_connections:
            try:
                await websocket.send_text(message)
            except Exception as e:
                logger.warning(f"Error sending message to global websocket: {e}")
                disconnected.append(websocket)

        # Remove disconnected sockets
        for websocket in disconnected:
            self.global_connections.remove(websocket)

    async def send_meeting_update(self, meeting_id: str, update_type: str, data: dict):
        """Send a structured update to meeting connections"""
        message = {
            "type": update_type,
            "meeting_id": meeting_id,
            "data": data,
            "timestamp": "2024-01-01T00:00:00Z"  # You'd use actual timestamp
        }
        await self.broadcast_to_meeting(meeting_id, json.dumps(message))

    async def send_transcription_update(self, meeting_id: str, transcription_segment: dict):
        """Send a transcription update to meeting connections"""
        await self.send_meeting_update(meeting_id, "transcription_update", transcription_segment)

    async def send_bot_status_update(self, meeting_id: str, bot_status: dict):
        """Send a bot status update to meeting connections"""
        await self.send_meeting_update(meeting_id, "bot_status_update", bot_status)

    def get_connection_count(self, meeting_id: str = None) -> int:
        """Get number of active connections"""
        if meeting_id:
            return len(self.meeting_connections.get(meeting_id, []))
        else:
            total = len(self.global_connections)
            for connections in self.meeting_connections.values():
                total += len(connections)
            return total
