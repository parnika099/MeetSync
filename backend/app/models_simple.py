from sqlalchemy import Column, Integer, String, DateTime, Float, Boolean, Text, JSON
from sqlalchemy.sql import func
from datetime import datetime
import uuid

from app.database import Base

class Meeting(Base):
    __tablename__ = "meetings"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String, nullable=False)
    meeting_url = Column(String, nullable=False)
    platform = Column(String, nullable=False)  # google_meet, zoom, microsoft_teams
    bot_id = Column(String, nullable=True)  # Bot ID from Recall.ai
    status = Column(String, default="created")  # created, bot_joining, recording, completed, error
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    started_at = Column(DateTime(timezone=True), nullable=True)
    ended_at = Column(DateTime(timezone=True), nullable=True)
    
    # Bot status fields
    bot_status = Column(String, nullable=True)  # connecting, connected, disconnected, error
    bot_joined_at = Column(DateTime(timezone=True), nullable=True)
    
    # Additional metadata
    extra_data = Column(JSON, nullable=True)

class Transcription(Base):
    __tablename__ = "transcriptions"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    meeting_id = Column(String, nullable=False)
    bot_id = Column(String, nullable=False)
    
    # Raw transcript data from Recall.ai
    raw_data = Column(JSON, nullable=True)
    
    # Formatted transcript for UI
    formatted_data = Column(JSON, nullable=True)
    
    # Summary information
    total_duration = Column(Float, nullable=True)
    speaker_count = Column(Integer, nullable=True)
    total_segments = Column(Integer, nullable=True)
    
    # Status
    status = Column(String, default="processing")  # processing, completed, error
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

class Analysis(Base):
    __tablename__ = "analysis"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    meeting_id = Column(String, nullable=False)
    analysis_type = Column(String, nullable=False)  # summary, action_items, key_points, sentiment
    title = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    extra_data = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
