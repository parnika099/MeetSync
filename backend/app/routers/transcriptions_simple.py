from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
import logging
from datetime import datetime

from app.database import get_db
from app.models_simple import Meeting, Transcription, Analysis
from app.schemas_simple import (
    TranscriptionResponse,
    AnalysisResponse,
    MessageResponse
)
from app.config import settings
from app.services.recall_service import RecallService
from app.services.recall_service_mock import MockRecallService
from app.utils.logger import logger

router = APIRouter()

def get_recall_service():
    if getattr(settings, "USE_MOCK_RECALL", True):
        return MockRecallService()
    return RecallService()

@router.get("/meeting/{meeting_id}", response_model=Optional[TranscriptionResponse])
async def get_meeting_transcription(
    meeting_id: str,
    db: Session = Depends(get_db)
):
    """Get transcription for a meeting"""
    
    # Check if meeting exists
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meeting not found"
        )
    
    # Get transcription
    transcription = db.query(Transcription).filter(
        Transcription.meeting_id == meeting_id
    ).first()
    
    if not transcription:
        # Try to fetch from Recall.ai if not in database
        if meeting.bot_id:
            return await fetch_and_store_transcription(meeting_id, meeting.bot_id, db)
        else:
            return None
    
    # Convert stored data to response format
    if transcription.formatted_data:
        response_data = transcription.formatted_data
        return TranscriptionResponse(
            id=transcription.id,
            meeting_id=transcription.meeting_id,
            bot_id=transcription.bot_id,
            status=transcription.status,
            transcript=response_data.get('transcript', []),
            summary=response_data.get('summary', {}),
            created_at=transcription.created_at,
            updated_at=transcription.updated_at
        )
    
    return None

@router.post("/meeting/{meeting_id}/refresh")
async def refresh_transcription(
    meeting_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Manually refresh transcription from Recall.ai"""
    
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meeting not found"
        )
    
    if not meeting.bot_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No bot associated with this meeting"
        )
    
    # Fetch transcription in background
    background_tasks.add_task(
        refresh_transcription_task, 
        meeting_id, 
        meeting.bot_id
    )
    
    return MessageResponse(message="Transcription refresh started")

@router.get("/meeting/{meeting_id}/analysis", response_model=List[AnalysisResponse])
async def get_meeting_analysis(
    meeting_id: str,
    analysis_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get analysis for a meeting"""
    
    query = db.query(Analysis).filter(Analysis.meeting_id == meeting_id)
    
    if analysis_type:
        query = query.filter(Analysis.analysis_type == analysis_type)
    
    analyses = query.all()
    return analyses

@router.post("/meeting/{meeting_id}/generate-summary")
async def generate_meeting_summary(
    meeting_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Generate AI summary for meeting"""
    
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meeting not found"
        )
    
    # Check if we have transcription
    transcription = db.query(Transcription).filter(
        Transcription.meeting_id == meeting_id
    ).first()
    
    if not transcription:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No transcription available for this meeting"
        )
    
    # Generate summary in background
    background_tasks.add_task(
        generate_summary_task,
        meeting_id,
        transcription.formatted_data
    )
    
    return MessageResponse(message="Summary generation started")

async def fetch_and_store_transcription(meeting_id: str, bot_id: str, db: Session) -> Optional[TranscriptionResponse]:
    """Fetch transcription from Recall.ai and store in database"""
    
    try:
        from app.config import settings
        if getattr(settings, "USE_MOCK_RECALL", True):
            recall_service = MockRecallService()
        else:
            recall_service = RecallService()
        transcript_data = await recall_service.get_transcript(bot_id)
        
        if not transcript_data:
            return None
        
        # Format transcript for UI
        formatted_data = recall_service.format_transcript_for_ui(
            transcript_data['data']
        )
        
        # Check if transcription already exists
        existing = db.query(Transcription).filter(
            Transcription.meeting_id == meeting_id
        ).first()
        
        if existing:
            # Update existing
            existing.raw_data = transcript_data
            existing.formatted_data = formatted_data
            existing.status = "completed"
            existing.total_duration = formatted_data['summary'].get('total_duration_seconds')
            existing.speaker_count = formatted_data['summary'].get('speaker_count')
            existing.total_segments = formatted_data['summary'].get('total_segments')
            existing.updated_at = datetime.utcnow()
            transcription = existing
        else:
            # Create new
            transcription = Transcription(
                meeting_id=meeting_id,
                bot_id=bot_id,
                raw_data=transcript_data,
                formatted_data=formatted_data,
                status="completed",
                total_duration=formatted_data['summary'].get('total_duration_seconds'),
                speaker_count=formatted_data['summary'].get('speaker_count'),
                total_segments=formatted_data['summary'].get('total_segments')
            )
            db.add(transcription)
        
        db.commit()
        db.refresh(transcription)
        
        return TranscriptionResponse(
            id=transcription.id,
            meeting_id=transcription.meeting_id,
            bot_id=transcription.bot_id,
            status=transcription.status,
            transcript=formatted_data.get('transcript', []),
            summary=formatted_data.get('summary', {}),
            created_at=transcription.created_at,
            updated_at=transcription.updated_at
        )
        
    except Exception as e:
        logger.error(f"Error fetching transcription: {e}")
        return None

async def refresh_transcription_task(meeting_id: str, bot_id: str):
    """Background task to refresh transcription"""
    from app.database import SessionLocal
    db = SessionLocal()
    
    try:
        await fetch_and_store_transcription(meeting_id, bot_id, db)
        logger.info(f"Refreshed transcription for meeting {meeting_id}")
    except Exception as e:
        logger.error(f"Error refreshing transcription for meeting {meeting_id}: {e}")
    finally:
        db.close()

async def generate_summary_task(meeting_id: str, transcription_data: dict):
    """Background task to generate AI summary"""
    from app.database import SessionLocal
    db = SessionLocal()
    
    try:
        # Simple summary generation (you could integrate with OpenAI/other AI services here)
        transcript_segments = transcription_data.get('transcript', [])
        summary_data = transcription_data.get('summary', {})
        
        # Create a basic summary
        speakers = summary_data.get('speakers', [])
        duration_minutes = round(summary_data.get('total_duration_seconds', 0) / 60, 1)
        
        summary_content = f"""
**Meeting Summary**

**Duration:** {duration_minutes} minutes
**Participants:** {', '.join(speakers)}
**Total Segments:** {summary_data.get('total_segments', 0)}

**Key Discussion Points:**
"""
        
        # Add first few meaningful segments as key points
        meaningful_segments = [
            seg for seg in transcript_segments[:10] 
            if len(seg.get('content', '').strip()) > 20
        ]
        
        for i, segment in enumerate(meaningful_segments[:5], 1):
            summary_content += f"\n{i}. {segment.get('speaker_name')}: {segment.get('content')[:100]}..."
        
        # Store analysis
        analysis = Analysis(
            meeting_id=meeting_id,
            analysis_type="summary",
            title="AI-Generated Meeting Summary",
            content=summary_content,
            extra_data={
                "generated_at": datetime.utcnow().isoformat(),
                "summary_stats": summary_data
            }
        )
        
        db.add(analysis)
        db.commit()
        
        logger.info(f"Generated summary for meeting {meeting_id}")
        
    except Exception as e:
        logger.error(f"Error generating summary for meeting {meeting_id}: {e}")
    finally:
        db.close()
