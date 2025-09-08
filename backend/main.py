from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from contextlib import asynccontextmanager
import uvicorn
from dotenv import load_dotenv

from app.database import create_tables
from app.config import settings
from app.routers import meetings_simple as meetings, transcriptions_simple as transcriptions
from app.websocket import WebSocketManager
from app.utils.logger import logger
from app.seed_mock_data import seed_mock_data_if_empty

# Load environment variables
load_dotenv()

# WebSocket manager for real-time updates
websocket_manager = WebSocketManager()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("🚀 Starting Meeting Minutes API")
    await create_tables()
    seed_mock_data_if_empty()
    yield
    # Shutdown
    logger.info("📴 Shutting down Meeting Minutes API")

# Create FastAPI app
app = FastAPI(
    title="Meeting Minutes API",
    description="AI-powered meeting transcription and analysis",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH"],
    allow_headers=["*"],
)

app.add_middleware(GZipMiddleware, minimum_size=1000)

# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "OK", "message": "Meeting Minutes API is running"}

# Include routers
app.include_router(meetings.router, prefix="/api/meetings", tags=["Meetings"])
app.include_router(transcriptions.router, prefix="/api/transcriptions", tags=["Transcriptions"])

# WebSocket endpoint for real-time updates
@app.websocket("/ws/{meeting_id}")
async def websocket_endpoint(websocket: WebSocket, meeting_id: str):
    await websocket_manager.connect(websocket, meeting_id)
    try:
        while True:
            data = await websocket.receive_text()
            await websocket_manager.broadcast_to_meeting(meeting_id, data)
    except WebSocketDisconnect:
        websocket_manager.disconnect(websocket, meeting_id)

# Global WebSocket endpoint  
@app.websocket("/ws")
async def global_websocket_endpoint(websocket: WebSocket):
    await websocket_manager.connect_global(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await websocket_manager.broadcast_global(data)
    except WebSocketDisconnect:
        websocket_manager.disconnect_global(websocket)

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info"
    )