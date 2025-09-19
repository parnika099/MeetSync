from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models import Meeting, MeetingParticipant, User
from app.schemas import (
    Meeting as MeetingSchema,
    MeetingCreate,
    MeetingUpdate,
    MeetingWithDetails,
    BotJoinRequest,
    BotResponse,
    MessageResponse,
    PaginatedResponse
)
from app.services.meeting_service import MeetingService
from app.services.bot_service import BotService
from app.dependencies import get_current_user

router = APIRouter()

@router.get("/", response_model=List[MeetingSchema])
async def get_meetings(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[str] = None,
    platform: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get list of meetings with optional filtering"""
    meeting_service = MeetingService(db)
    meetings = await meeting_service.get_meetings(
        skip=skip,
        limit=limit,
        status=status,
        platform=platform,
        user_id=current_user.id
    )
    return meetings

@router.get("/{meeting_id}", response_model=MeetingWithDetails)
async def get_meeting(
    meeting_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get meeting by ID with full details"""
    meeting_service = MeetingService(db)
    meeting = await meeting_service.get_meeting_by_id(meeting_id)
    
    if not meeting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meeting not found"
        )
    
    # Check if user has access to this meeting
    if not await meeting_service.user_has_access(meeting_id, current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    return meeting

@router.post("/", response_model=MeetingSchema)
async def create_meeting(
    meeting: MeetingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new meeting"""
    meeting_service = MeetingService(db)
    
    # Validate meeting URL format
    if meeting.meeting_url:
        if not meeting_service.validate_meeting_url(meeting.meeting_url, meeting.platform):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid meeting URL format for the specified platform"
            )
    
    created_meeting = await meeting_service.create_meeting(meeting, current_user.id)
    return created_meeting

@router.put("/{meeting_id}", response_model=MeetingSchema)
async def update_meeting(
    meeting_id: str,
    meeting_update: MeetingUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update meeting details"""
    meeting_service = MeetingService(db)
    
    # Check if meeting exists and user has access
    existing_meeting = await meeting_service.get_meeting_by_id(meeting_id)
    if not existing_meeting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meeting not found"
        )
    
    if not await meeting_service.user_has_access(meeting_id, current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    updated_meeting = await meeting_service.update_meeting(meeting_id, meeting_update)
    return updated_meeting

@router.delete("/{meeting_id}")
async def delete_meeting(
    meeting_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a meeting"""
    meeting_service = MeetingService(db)
    
    # Check if meeting exists and user has access
    if not await meeting_service.user_has_access(meeting_id, current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    await meeting_service.delete_meeting(meeting_id)
    return MessageResponse(message="Meeting deleted successfully")

@router.post("/{meeting_id}/join-bot", response_model=BotResponse)
async def join_bot_to_meeting(
    meeting_id: str,
    bot_request: BotJoinRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Join bot to a meeting for recording and transcription"""
    meeting_service = MeetingService(db)
    bot_service = BotService(db)
    
    # Check if meeting exists and user has access
    meeting = await meeting_service.get_meeting_by_id(meeting_id)
    if not meeting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meeting not found"
        )
    
    if not await meeting_service.user_has_access(meeting_id, current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    # Join bot to meeting
    try:
        bot_response = await bot_service.join_meeting(meeting, bot_request)
        
        # Update meeting with bot info
        await meeting_service.update_bot_status(
            meeting_id, 
            bot_response.bot_id, 
            bot_response.status.is_joined
        )
        
        return bot_response
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to join bot to meeting: {str(e)}"
        )

@router.post("/{meeting_id}/leave-bot")
async def remove_bot_from_meeting(
    meeting_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Remove bot from meeting"""
    meeting_service = MeetingService(db)
    bot_service = BotService(db)
    
    # Check if meeting exists and user has access
    meeting = await meeting_service.get_meeting_by_id(meeting_id)
    if not meeting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meeting not found"
        )
    
    if not await meeting_service.user_has_access(meeting_id, current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    if not meeting.bot_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No bot is currently in this meeting"
        )
    
    try:
        await bot_service.leave_meeting(meeting.bot_id)
        
        # Update meeting status
        await meeting_service.update_bot_status(meeting_id, None, False)
        
        return MessageResponse(message="Bot removed from meeting successfully")
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to remove bot from meeting: {str(e)}"
        )

@router.get("/{meeting_id}/bot-status")
async def get_bot_status(
    meeting_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get current bot status in meeting"""
    meeting_service = MeetingService(db)
    bot_service = BotService(db)
    
    # Check if meeting exists and user has access
    meeting = await meeting_service.get_meeting_by_id(meeting_id)
    if not meeting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meeting not found"
        )
    
    if not await meeting_service.user_has_access(meeting_id, current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    if not meeting.bot_id:
        return {
            "is_joined": False,
            "status": "not_joined",
            "bot_id": None
        }
    
    try:
        bot_status = await bot_service.get_bot_status(meeting.bot_id)
        return {
            "bot_id": meeting.bot_id,
            **bot_status.dict()
        }
    except Exception as e:
        return {
            "is_joined": False,
            "status": "error",
            "error": str(e),
            "bot_id": meeting.bot_id
        }

@router.post("/{meeting_id}/start")
async def start_meeting(
    meeting_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Start a meeting"""
    meeting_service = MeetingService(db)
    
    if not await meeting_service.user_has_access(meeting_id, current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    meeting = await meeting_service.start_meeting(meeting_id)
    return meeting

@router.post("/{meeting_id}/end")
async def end_meeting(
    meeting_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """End a meeting"""
    meeting_service = MeetingService(db)
    
    if not await meeting_service.user_has_access(meeting_id, current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    meeting = await meeting_service.end_meeting(meeting_id)
    return meeting
