"""
Seed database with mock meetings, transcriptions, and analysis when using mock mode.
"""
from datetime import datetime, timedelta
from app.database import SessionLocal
from app.models_simple import Meeting, Transcription, Analysis
from app.services.recall_service_mock import MOCK_TRANSCRIPT_RAW
from app.services.recall_service import RecallService
from app.utils.logger import logger


def _format_mock_transcript():
    """Format mock raw transcript for UI (same as RecallService.format_transcript_for_ui)."""
    return RecallService().format_transcript_for_ui(MOCK_TRANSCRIPT_RAW)


def seed_mock_data_if_empty():
    """If no meetings exist and USE_MOCK_RECALL is True, seed demo data."""
    from app.config import settings
    if not getattr(settings, "USE_MOCK_RECALL", True):
        return
    db = SessionLocal()
    try:
        if db.query(Meeting).count() > 0:
            return
        logger.info("Seeding mock meetings and transcriptions...")
        now = datetime.utcnow()
        past = now - timedelta(hours=2)

        # Meeting 1: has transcription + analysis
        m1 = Meeting(
            id="seed-meeting-1",
            title="Team Standup",
            meeting_url="https://meet.google.com/abc-def-ghi",
            platform="google_meet",
            bot_id="mock-bot-standup",
            status="completed",
            bot_status="connected",
            created_at=past,
            started_at=past,
            ended_at=past + timedelta(minutes=15),
            bot_joined_at=past,
        )
        db.add(m1)

        formatted = _format_mock_transcript()
        t1 = Transcription(
            id="seed-transcription-1",
            meeting_id=m1.id,
            bot_id=m1.bot_id,
            raw_data={"data": MOCK_TRANSCRIPT_RAW},
            formatted_data=formatted,
            status="completed",
            total_duration=formatted["summary"]["total_duration_seconds"],
            speaker_count=formatted["summary"]["speaker_count"],
            total_segments=formatted["summary"]["total_segments"],
        )
        db.add(t1)

        a1 = Analysis(
            id="seed-analysis-1",
            meeting_id=m1.id,
            analysis_type="summary",
            title="AI-Generated Meeting Summary",
            content="""**Meeting Summary**

**Duration:** 0.3 minutes
**Participants:** Alex, Jordan, Sam
**Total Segments:** 6

**Key Discussion Points:**

1. Alex: Welcome everyone to the standup. Let's go around and share updates....
2. Jordan: I finished the API integration for the auth flow. Next I'll work on the frontend...
3. Sam: I'm still debugging the WebSocket reconnection issue. Should be done by tomorrow....
""",
            extra_data={"generated_at": now.isoformat()},
        )
        db.add(a1)

        # Meeting 2: recording in progress (mock)
        m2 = Meeting(
            id="seed-meeting-2",
            title="Sprint Planning",
            meeting_url="https://zoom.us/j/1234567890",
            platform="zoom",
            bot_id="mock-bot-sprint",
            status="recording",
            bot_status="connected",
            created_at=now - timedelta(minutes=30),
            started_at=now - timedelta(minutes=25),
            bot_joined_at=now - timedelta(minutes=24),
        )
        db.add(m2)

        # Meeting 3: just created
        m3 = Meeting(
            id="seed-meeting-3",
            title="Product Review",
            meeting_url="https://teams.microsoft.com/l/meetup-join/19%3ameeting_xxx",
            platform="microsoft_teams",
            status="created",
            created_at=now,
        )
        db.add(m3)

        db.commit()
        logger.info("Mock data seeded: 3 meetings, 1 transcription, 1 analysis")
    except Exception as e:
        logger.exception("Failed to seed mock data: %s", e)
        db.rollback()
    finally:
        db.close()
