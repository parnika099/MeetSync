from pydantic import BaseModel, HttpUrl, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

# Meeting schemas
class MeetingCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    meeting_url: str = Field(..., min_length=1)
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "Team Standup",
                "meeting_url": "https://meet.google.com/abc-def-ghi"
            }
        }

class MeetingResponse(BaseModel):
    id: str
    title: str
    meeting_url: str
    platform: str
    bot_id: Optional[str] = None
    status: str
    bot_status: Optional[str] = None
    created_at: datetime
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    bot_joined_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class MeetingList(BaseModel):
    meetings: List[MeetingResponse]
    total: int

# Bot management schemas
class BotJoinResponse(BaseModel):
    success: bool
    bot_id: str
    message: str
    status: str

class BotStatusResponse(BaseModel):
    bot_id: str
    status: str
    is_connected: bool
    error: Optional[str] = None

# Transcription schemas
class TranscriptionSegment(BaseModel):
    speaker_name: str
    speaker_id: Optional[str] = None
    content: str
    start_time: float
    end_time: float
    absolute_start: Optional[str] = None
    absolute_end: Optional[str] = None
    is_host: bool = False
    platform: str = "unknown"

class TranscriptionSummary(BaseModel):
    total_duration_seconds: float
    speaker_count: int
    speakers: List[str]
    total_segments: int

class TranscriptionResponse(BaseModel):
    id: str
    meeting_id: str
    bot_id: str
    status: str
    transcript: List[TranscriptionSegment]
    summary: TranscriptionSummary
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Analysis schemas
class AnalysisCreate(BaseModel):
    meeting_id: str
    analysis_type: str = Field(..., pattern="^(summary|action_items|key_points|sentiment)$")
    title: str
    content: str
    extra_data: Optional[Dict[str, Any]] = None

class AnalysisResponse(BaseModel):
    id: str
    meeting_id: str
    analysis_type: str
    title: str
    content: str
    extra_data: Optional[Dict[str, Any]] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

# WebSocket message schemas
class WebSocketMessage(BaseModel):
    type: str
    meeting_id: Optional[str] = None
    data: Dict[str, Any]

# Common response schemas
class MessageResponse(BaseModel):
    message: str
    success: bool = True

class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
    success: bool = False
