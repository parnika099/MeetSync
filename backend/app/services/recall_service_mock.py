"""
Mock Recall service for local development and demo.
Returns fake bot IDs, status, and transcript data without calling Recall.ai.
"""
import uuid
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

# Mock transcript raw format (same structure Recall.ai returns for format_transcript_for_ui)
MOCK_TRANSCRIPT_RAW = [
    {
        "participant": {"name": "Alex", "id": "p1", "is_host": True, "platform": "google_meet"},
        "words": [
            {"text": "Welcome everyone to the standup.", "start_timestamp": {"relative": 0}, "end_timestamp": {"relative": 2.1}},
            {"text": "Let's go around and share updates.", "start_timestamp": {"relative": 2.5}, "end_timestamp": {"relative": 5.0}},
        ],
    },
    {
        "participant": {"name": "Jordan", "id": "p2", "is_host": False, "platform": "google_meet"},
        "words": [
            {"text": "I finished the API integration for the auth flow.", "start_timestamp": {"relative": 6.0}, "end_timestamp": {"relative": 9.2}},
            {"text": "Next I'll work on the frontend login page.", "start_timestamp": {"relative": 9.5}, "end_timestamp": {"relative": 12.0}},
        ],
    },
    {
        "participant": {"name": "Sam", "id": "p3", "is_host": False, "platform": "google_meet"},
        "words": [
            {"text": "I'm still debugging the WebSocket reconnection issue.", "start_timestamp": {"relative": 13.0}, "end_timestamp": {"relative": 16.5}},
            {"text": "Should be done by tomorrow.", "start_timestamp": {"relative": 17.0}, "end_timestamp": {"relative": 18.2}},
        ],
    },
]


class MockRecallService:
    """Mock Recall.ai service: same interface, no external API calls."""

    def detect_meeting_platform(self, meeting_url: str) -> str:
        if "meet.google.com" in meeting_url:
            return "google_meet"
        elif "zoom.us" in meeting_url:
            return "zoom"
        elif "teams.microsoft.com" in meeting_url:
            return "microsoft_teams"
        return "unknown"

    async def create_bot(self, meeting_url: str, config: Optional[Dict] = None) -> Dict[str, Any]:
        bot_id = f"mock-bot-{uuid.uuid4().hex[:12]}"
        logger.info(f"[MOCK] Created bot {bot_id} for {meeting_url}")
        return {"id": bot_id, "status": "joining", "meeting_url": meeting_url}

    async def get_bot_status(self, bot_id: str) -> Dict[str, Any]:
        if not bot_id.startswith("mock-bot-"):
            return {"status_changes": [{"code": "unknown"}]}
        return {
            "id": bot_id,
            "status_changes": [{"code": "bot_connected"}],
            "recordings": [],
        }

    async def delete_bot(self, bot_id: str) -> bool:
        logger.info(f"[MOCK] Deleted bot {bot_id}")
        return True

    async def get_transcript(self, bot_id: str) -> Optional[Dict[str, Any]]:
        """Return mock transcript in the same shape as real Recall response."""
        return {
            "transcript_id": f"mock-tx-{uuid.uuid4().hex[:8]}",
            "bot_id": bot_id,
            "data": MOCK_TRANSCRIPT_RAW,
            "recording_id": f"mock-rec-{uuid.uuid4().hex[:8]}",
            "provider": {"name": "mock"},
        }

    async def list_bots(self, limit: int = 50) -> Dict[str, Any]:
        return {"results": [], "count": 0}

    def format_transcript_for_ui(self, transcript_data: list) -> Dict[str, Any]:
        """Reuse same formatting logic as real service."""
        from app.services.recall_service import RecallService
        return RecallService().format_transcript_for_ui(transcript_data)
