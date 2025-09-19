from fastapi import APIRouter, Depends, HTTPException, status, Query, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
import logging
from datetime import datetime

from app.database import get_db
from app.models_simple import Meeting, Transcription
from app.schemas_simple import (
    MeetingCreate,
    MeetingResponse, 
    MeetingList,
    BotJoinResponse,
    BotStatusResponse,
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

@router.post("/", response_model=MeetingResponse)
async def create_meeting_and_join_bot(
    meeting: MeetingCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    recall_service: RecallService = Depends(get_recall_service)
):
    """Create a new meeting and automatically join bot"""
    
    # Detect platform from URL
    platform = recall_service.detect_meeting_platform(meeting.meeting_url)
    
    # Create meeting in database
    db_meeting = Meeting(
        title=meeting.title,
        meeting_url=meeting.meeting_url,
        platform=platform,
        status="created"
    )
    
    db.add(db_meeting)
    db.commit()
    db.refresh(db_meeting)
    
    logger.info(f"Created meeting: {db_meeting.id}")
    
    # Join bot to meeting in background
    background_tasks.add_task(join_bot_to_meeting, db_meeting.id, recall_service)
    
    return db_meeting

@router.get("/", response_model=MeetingList)
async def get_meetings(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get list of meetings"""
    query = db.query(Meeting)
    
    if status:
        query = query.filter(Meeting.status == status)
    
    total = query.count()
    meetings = query.offset(skip).limit(limit).all()
    
    return {"meetings": meetings, "total": total}

@router.get("/{meeting_id}", response_model=MeetingResponse)
async def get_meeting(
    meeting_id: str,
    db: Session = Depends(get_db)
):
    """Get meeting by ID"""
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    
    if not meeting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meeting not found"
        )
    
    return meeting

@router.get("/{meeting_id}/bot-status", response_model=BotStatusResponse)
async def get_meeting_bot_status(
    meeting_id: str,
    db: Session = Depends(get_db),
    recall_service: RecallService = Depends(get_recall_service)
):
    """Get bot status for a meeting"""
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    
    if not meeting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meeting not found"
        )
    
    if not meeting.bot_id:
        return BotStatusResponse(
            bot_id="",
            status="not_joined",
            is_connected=False
        )
    
    try:
        bot_data = await recall_service.get_bot_status(meeting.bot_id)
        bot_status = bot_data.get('status_changes', [])
        current_status = bot_status[-1].get('code') if bot_status else 'unknown'
        
        return BotStatusResponse(
            bot_id=meeting.bot_id,
            status=current_status,
            is_connected=current_status == 'bot_connected'
        )
        
    except Exception as e:
        logger.error(f"Error getting bot status: {e}")
        return BotStatusResponse(
            bot_id=meeting.bot_id,
            status="error",
            is_connected=False,
            error=str(e)
        )

@router.post("/{meeting_id}/stop-bot")
async def stop_bot(
    meeting_id: str,
    db: Session = Depends(get_db),
    recall_service: RecallService = Depends(get_recall_service)
):
    """Stop the bot for a meeting"""
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    
    if not meeting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meeting not found"
        )
    
    if not meeting.bot_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No bot is currently active for this meeting"
        )
    
    try:
        await recall_service.delete_bot(meeting.bot_id)
        
        # Update meeting status
        meeting.status = "completed"
        meeting.ended_at = datetime.utcnow()
        db.commit()
        
        return MessageResponse(message="Bot stopped successfully")
        
    except Exception as e:
        logger.error(f"Error stopping bot: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to stop bot: {str(e)}"
        )

@router.delete("/{meeting_id}")
async def delete_meeting(
    meeting_id: str,
    db: Session = Depends(get_db),
    recall_service: RecallService = Depends(get_recall_service)
):
    """Delete a meeting and stop its bot"""
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    
    if not meeting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meeting not found"
        )
    
    # Stop bot if it's running
    if meeting.bot_id:
        try:
            await recall_service.delete_bot(meeting.bot_id)
        except Exception as e:
            logger.warning(f"Failed to stop bot before deleting meeting: {e}")
    
    # Delete related transcriptions
    db.query(Transcription).filter(Transcription.meeting_id == meeting_id).delete()
    
    # Delete meeting
    db.delete(meeting)
    db.commit()
    
    return MessageResponse(message="Meeting deleted successfully")

async def join_bot_to_meeting(meeting_id: str, recall_service: RecallService):
    """Background task to join bot to meeting"""
    # Get a new database session for the background task
    from app.database import SessionLocal
    db = SessionLocal()
    
    try:
        meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
        if not meeting:
            logger.error(f"Meeting {meeting_id} not found for bot joining")
            return
        
        # Update status to indicate bot is joining
        meeting.status = "bot_joining"
        db.commit()
        
        logger.info(f"Joining bot to meeting: {meeting.meeting_url}")
        
        # Create bot using Recall.ai
        bot_data = await recall_service.create_bot(meeting.meeting_url)
        bot_id = bot_data.get('id')
        
        if bot_id:
            # Update meeting with bot info
            meeting.bot_id = bot_id
            meeting.status = "recording"
            meeting.bot_status = "connecting"
            meeting.started_at = datetime.utcnow()
            meeting.bot_joined_at = datetime.utcnow()
            db.commit()
            
            logger.info(f"Bot {bot_id} successfully joined meeting {meeting_id}")
        else:
            meeting.status = "error"
            db.commit()
            logger.error("Failed to get bot ID from Recall.ai response")
            
    except Exception as e:
        logger.error(f"Error joining bot to meeting {meeting_id}: {e}")
        if meeting:
            meeting.status = "error"
            db.commit()
            
    finally:
        db.close()
