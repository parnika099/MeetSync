# MeetSync - AI-Powered Transcription Platform

A comprehensive meeting transcription and analysis platform that automatically joins online meetings, records conversations, and provides AI-generated summaries and insights.

## 🚀 Features

- **Multi-Platform Support**: Compatible with Google Meet, Zoom, and Microsoft Teams
- **Real-Time Transcription**: Live transcription with speaker identification
- **AI-Powered Analysis**: Automatic meeting summaries, key points extraction, and action items
- **WebSocket Integration**: Real-time updates for meeting status and transcription progress
- **Modern Web Interface**: Responsive React frontend with TypeScript
- **RESTful API**: FastAPI backend with comprehensive endpoints

## 📸 Screenshots

| Main screen | All meetings |
|-------------|--------------|
| ![Main screen](screenshots/main_screen.png) | ![All meetings](screenshots/all_meetings.png) |

| Action items | API documentation |
|--------------|-------------------|
| ![Action items](screenshots/action_items.png) | ![Backend endpoints](screenshots/backend_endpoints.png) |

- **Main screen** — Create a meeting and join with the AI bot.
- **All meetings** — List of past and active meetings with status.
- **Action items** — AI-extracted action items from transcriptions.
- **API documentation** — Interactive Swagger/OpenAPI docs at `/docs`.

## 🏗️ Architecture

### Backend (FastAPI + Python)
- **Framework**: FastAPI with async support
- **Database**: SQLite with SQLAlchemy ORM
- **Integration**: Third-party meeting bot service for recording
- **Real-time**: WebSocket support for live updates
- **API Documentation**: Auto-generated OpenAPI/Swagger docs

### Frontend (React + TypeScript)
- **Framework**: React 18 with TypeScript
- **Build Tool**: Vite for fast development and building
- **Styling**: TailwindCSS for responsive design
- **State Management**: TanStack Query (React Query)
- **Icons**: Lucide React icons

### Integration Layer
- **Platform Support**: Modular integration system for different meeting platforms
- **Bot Management**: Automated bot joining and leaving
- **Transcription Processing**: Real-time and post-meeting transcript processing

## 📋 Prerequisites

- [uv](https://docs.astral.sh/uv/) (Python package manager) — install with: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Python 3.9+ (uv will install one if needed)
- Node.js 18+
- npm or yarn

## 🛠️ Installation & Setup

### Backend Setup (uv)

The backend uses a **uv** virtual environment (`.venv` inside `backend/`). All Python commands run inside this environment.

1. **Navigate to backend and create venv + install dependencies:**
   ```bash
   cd backend
   uv sync
   ```
   This creates `backend/.venv` and installs all dependencies from `pyproject.toml`.

2. **Optional — environment configuration:**
   Copy `backend/.env.example` to `backend/.env` and adjust if needed. Defaults use mock data (`USE_MOCK_RECALL=true`).

3. **Run the backend:**
   ```bash
   uv run python main.py
   ```
   Or from the repo root: `npm run dev:backend`

The backend will be available at `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start development server:**
   ```bash
   npm run dev
   ```

The frontend will be available at `http://localhost:3000`

## 🔧 Configuration

### Meeting Platforms

The platform supports the following meeting services:

- **Google Meet**: `https://meet.google.com/xxx-xxx-xxx`
- **Zoom**: `https://zoom.us/j/xxxxxxxxxx`
- **Microsoft Teams**: `https://teams.microsoft.com/l/meetup-join/...`

### API Configuration

Update `backend/app/config.py` to modify:
- Database settings
- CORS origins
- Meeting service credentials
- Logging configuration

## 🎯 Usage

### Creating a Meeting Session

1. **Access the application** at `http://localhost:3000`
2. **Enter meeting details**:
   - Meeting title
   - Meeting URL (Google Meet, Zoom, or Teams)
3. **Click "Join Meeting with AI Bot"**
4. **Monitor progress** in real-time

### Viewing Transcriptions

1. **Navigate to "Meetings"** to see all sessions
2. **Click on any meeting** to view details
3. **View real-time transcription** as it's generated
4. **Access AI-generated summaries** in the Analysis tab

### API Usage

The backend provides comprehensive REST endpoints:

```bash
# Create a new meeting
POST /api/meetings/
{
  "title": "Team Standup",
  "meeting_url": "https://meet.google.com/abc-def-ghi"
}

# Get meeting details
GET /api/meetings/{meeting_id}

# Get transcription
GET /api/transcriptions/meeting/{meeting_id}

# Generate summary
POST /api/transcriptions/meeting/{meeting_id}/generate-summary
```

## 📊 API Endpoints

### Meetings
- `POST /api/meetings/` - Create new meeting and join bot
- `GET /api/meetings/` - List all meetings
- `GET /api/meetings/{meeting_id}` - Get meeting details
- `GET /api/meetings/{meeting_id}/bot-status` - Get bot status
- `POST /api/meetings/{meeting_id}/stop-bot` - Stop recording bot
- `DELETE /api/meetings/{meeting_id}` - Delete meeting

### Transcriptions
- `GET /api/transcriptions/meeting/{meeting_id}` - Get meeting transcription
- `POST /api/transcriptions/meeting/{meeting_id}/refresh` - Refresh transcription
- `GET /api/transcriptions/meeting/{meeting_id}/analysis` - Get analysis
- `POST /api/transcriptions/meeting/{meeting_id}/generate-summary` - Generate AI summary

### WebSocket
- `ws://localhost:8000/ws/{meeting_id}` - Real-time meeting updates
- `ws://localhost:8000/ws` - Global updates

## 🔄 Real-Time Features

### WebSocket Events

The platform provides real-time updates through WebSocket connections:

- **Bot Status Updates**: Connection status, errors
- **Transcription Updates**: New transcript segments
- **Meeting Status Changes**: Recording start/stop events

### Event Types

```typescript
interface WebSocketMessage {
  type: 'bot_status_update' | 'transcription_update' | 'meeting_status_change'
  meeting_id: string
  data: any
  timestamp: string
}
```

## 📱 Frontend Components

### Pages
- **HomePage**: Meeting URL input and platform detection
- **MeetingsListPage**: Overview of all meetings
- **MeetingPage**: Detailed view with transcription and analysis

### Key Features
- **Responsive Design**: Works on desktop and mobile
- **Real-time Updates**: Live transcription and status updates
- **Error Handling**: Comprehensive error states and notifications
- **Loading States**: Smooth loading indicators throughout

## 🧪 Development

### Backend Development

```bash
# Run with auto-reload
python main.py

# Run tests
pytest

# Format code
black .

# Type checking
mypy .
```

### Frontend Development

```bash
# Development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Linting
npm run lint
```

## 🗃️ Database Schema

The application uses SQLite with the following main entities:

- **Meeting**: Core meeting information and bot status
- **Transcription**: Processed transcript data and metadata
- **Analysis**: AI-generated summaries and insights

## 🔐 Security Notes

- The application currently runs without authentication for simplicity
- In production, implement proper authentication and authorization
- Secure API keys and meeting service credentials
- Use HTTPS in production environments

## 🚀 Deployment

### Backend Deployment

1. **Set production environment variables**
2. **Use a production ASGI server** (Gunicorn + Uvicorn)
3. **Configure proper database** (PostgreSQL recommended)
4. **Set up reverse proxy** (Nginx)

### Frontend Deployment

1. **Build the application**: `npm run build`
2. **Serve static files** from the `dist` directory
3. **Configure routing** for SPA (Single Page Application)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Check the API documentation at `http://localhost:8000/docs`
- Review the application logs in the `logs/` directory
- Ensure all environment variables are properly configured

## 🔮 Future Enhancements

- **Authentication & Authorization**: User management system
- **Enhanced AI Analysis**: Sentiment analysis, topic detection
- **Calendar Integration**: Automatic meeting detection
- **Export Features**: PDF reports, email summaries
- **Mobile Application**: Native mobile apps
- **Advanced Analytics**: Meeting insights and trends
