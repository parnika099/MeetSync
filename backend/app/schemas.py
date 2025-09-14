from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

# Enums for schemas
class PlatformEnum(str, Enum):
    GOOGLE_MEET = "GOOGLE_MEET"
    ZOOM = "ZOOM"
    MICROSOFT_TEAMS = "MICROSOFT_TEAMS"
    OTHER = "OTHER"

class MeetingStatusEnum(str, Enum):
    SCHEDULED = "SCHEDULED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"

class ParticipantRoleEnum(str, Enum):
    HOST = "HOST"
    CO_HOST = "CO_HOST"
    PARTICIPANT = "PARTICIPANT"

class AnalysisTypeEnum(str, Enum):
    SUMMARY = "SUMMARY"
    KEY_POINTS = "KEY_POINTS"
    DECISIONS = "DECISIONS"
    SENTIMENT = "SENTIMENT"
    TOPICS = "TOPICS"

class PriorityEnum(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    URGENT = "URGENT"

class ActionItemStatusEnum(str, Enum):
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"

# Base schemas
class UserBase(BaseModel):
    email: EmailStr
    name: str
    avatar: Optional[str] = None

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    name: Optional[str] = None
    avatar: Optional[str] = None

class User(UserBase):
    id: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

# Meeting schemas
class MeetingBase(BaseModel):
    title: str
    description: Optional[str] = None
    platform: PlatformEnum
    meeting_url: Optional[str] = None
    scheduled_at: Optional[datetime] = None

class MeetingCreate(MeetingBase):
    pass

class MeetingUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[MeetingStatusEnum] = None
    scheduled_at: Optional[datetime] = None
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None

class Meeting(MeetingBase):
    id: str
    bot_id: Optional[str] = None
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    duration: Optional[int] = None
    status: MeetingStatusEnum
    recording_url: Optional[str] = None
    bot_joined: bool
    bot_joined_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class MeetingWithDetails(Meeting):
    participants: List["MeetingParticipant"] = []
    transcriptions: List["Transcription"] = []
    analysis: List["Analysis"] = []
    action_items: List["ActionItem"] = []

# Bot control schemas
class BotJoinRequest(BaseModel):
    meeting_url: str
    record_audio: bool = True
    record_video: bool = False
    record_screen: bool = True
    output_formats: List[str] = ["mp3", "txt"]

class BotStatus(BaseModel):
    is_joined: bool
    joined_at: Optional[datetime] = None
    status: str  # connecting, connected, disconnected, error
    error: Optional[str] = None

class BotResponse(BaseModel):
    bot_id: str
    status: BotStatus

# Participant schemas
class MeetingParticipantBase(BaseModel):
    user_id: str
    role: ParticipantRoleEnum = ParticipantRoleEnum.PARTICIPANT

class MeetingParticipantCreate(MeetingParticipantBase):
    meeting_id: str

class MeetingParticipant(MeetingParticipantBase):
    id: str
    meeting_id: str
    joined_at: Optional[datetime] = None
    left_at: Optional[datetime] = None
    duration: Optional[int] = None
    created_at: datetime
    user: Optional[User] = None
    
    model_config = ConfigDict(from_attributes=True)

# Transcription schemas
class TranscriptionBase(BaseModel):
    speaker_id: Optional[str] = None
    speaker_name: Optional[str] = None
    content: str
    start_time: float
    end_time: float
    confidence: Optional[float] = None

class TranscriptionCreate(TranscriptionBase):
    meeting_id: str

class Transcription(TranscriptionBase):
    id: str
    meeting_id: str
    is_processed: bool
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

# Analysis schemas
class AnalysisBase(BaseModel):
    type: AnalysisTypeEnum
    title: str
    content: str
    metadata: Optional[Dict[str, Any]] = None
    confidence: Optional[float] = None

class AnalysisCreate(AnalysisBase):
    meeting_id: str

class Analysis(AnalysisBase):
    id: str
    meeting_id: str
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

# Action Item schemas
class ActionItemBase(BaseModel):
    title: str
    description: Optional[str] = None
    priority: PriorityEnum = PriorityEnum.MEDIUM
    due_date: Optional[datetime] = None

class ActionItemCreate(ActionItemBase):
    meeting_id: str
    assignee_id: Optional[str] = None

class ActionItemUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[PriorityEnum] = None
    status: Optional[ActionItemStatusEnum] = None
    assignee_id: Optional[str] = None
    due_date: Optional[datetime] = None
    completed_at: Optional[datetime] = None

class ActionItem(ActionItemBase):
    id: str
    meeting_id: str
    assignee_id: Optional[str] = None
    status: ActionItemStatusEnum
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    assignee: Optional[User] = None
    
    model_config = ConfigDict(from_attributes=True)

# Auth schemas
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    email: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

# WebSocket schemas
class WebSocketMessage(BaseModel):
    type: str
    meeting_id: Optional[str] = None
    data: Dict[str, Any]

# Response schemas
class MessageResponse(BaseModel):
    message: str
    success: bool = True

class PaginatedResponse(BaseModel):
    items: List[Any]
    total: int
    page: int
    per_page: int
    total_pages: int

# Platform configuration schema
class PlatformConfig(BaseModel):
    platform: str
    supports_recording: bool
    supports_transcription: bool
    supports_screen_sharing: bool
    max_participants: int
    features: List[str]
