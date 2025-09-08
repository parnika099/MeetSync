from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    # App Settings
    APP_NAME: str = "Meeting Minutes API"
    DEBUG: bool = False
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Database
    DATABASE_URL: str = "sqlite:///./meeting_minutes.db"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-this-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "https://localhost:3000",
    ]
    
    # Mock mode: use mock data and in-memory bot (no real Recall.ai calls)
    USE_MOCK_RECALL: bool = True

    # Recall.ai API Configuration (used when USE_MOCK_RECALL=False)
    RECALL_API_KEY: str = "2f6c50fab107440f927ad1acd2652095e45bf248"
    RECALL_API_URL: str = "https://us-west-2.recall.ai/api/v1"
    
    # Platform Credentials
    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""
    GOOGLE_API_KEY: str = ""
    
    ZOOM_API_KEY: str = ""
    ZOOM_API_SECRET: str = ""
    ZOOM_SDK_KEY: str = ""
    ZOOM_SDK_SECRET: str = ""
    
    TEAMS_TENANT_ID: str = ""
    TEAMS_CLIENT_ID: str = ""
    TEAMS_CLIENT_SECRET: str = ""
    TEAMS_APP_ID: str = ""
    
    # Redis (for caching and real-time features)
    REDIS_URL: str = "redis://localhost:6379"
    
    # File Upload
    UPLOAD_DIR: str = "uploads"
    MAX_FILE_SIZE: int = 50 * 1024 * 1024  # 50MB
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
