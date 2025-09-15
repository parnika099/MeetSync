import httpx
import logging
from typing import Dict, Any, Optional
from app.config import settings

logger = logging.getLogger(__name__)

class RecallService:
    def __init__(self):
        self.api_url = "https://us-west-2.recall.ai/api/v1"
        self.api_key = settings.RECALL_API_KEY
        self.headers = {
            "Authorization": f"Token {self.api_key}",
            "Content-Type": "application/json"
        }
    
    def detect_meeting_platform(self, meeting_url: str) -> str:
        """Detect the meeting platform from the URL"""
        if "meet.google.com" in meeting_url:
            return "google_meet"
        elif "zoom.us" in meeting_url:
            return "zoom"
        elif "teams.microsoft.com" in meeting_url:
            return "microsoft_teams"
        else:
            return "unknown"
    
    async def create_bot(self, meeting_url: str, config: Optional[Dict] = None) -> Dict[str, Any]:
        """Create a bot for the meeting using Recall.ai API"""
        try:
            # Default config for low latency transcription
            default_config = {
                "meeting_url": meeting_url,
                "recording_config": {
                    "transcript": {
                        "provider": {
                            "recallai_streaming": {
                                "mode": "prioritize_low_latency",
                                "language_code": "en"
                            }
                        }
                    }
                }
            }
            
            # Merge with custom config if provided
            if config:
                default_config.update(config)
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.api_url}/bot/",
                    headers=self.headers,
                    json=default_config,
                    timeout=30.0
                )
                response.raise_for_status()
                
                bot_data = response.json()
                logger.info(f"Successfully created bot: {bot_data.get('id')}")
                return bot_data
                
        except httpx.HTTPError as e:
            logger.error(f"Failed to create bot: {e}")
            raise Exception(f"Failed to create bot: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error creating bot: {e}")
            raise Exception(f"Unexpected error: {str(e)}")
    
    async def get_bot_status(self, bot_id: str) -> Dict[str, Any]:
        """Get the current status of a bot"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.api_url}/bot/{bot_id}/",
                    headers=self.headers,
                    timeout=30.0
                )
                response.raise_for_status()
                
                return response.json()
                
        except httpx.HTTPError as e:
            logger.error(f"Failed to get bot status: {e}")
            raise Exception(f"Failed to get bot status: {str(e)}")
    
    async def delete_bot(self, bot_id: str) -> bool:
        """Delete/stop a bot"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.delete(
                    f"{self.api_url}/bot/{bot_id}/",
                    headers=self.headers,
                    timeout=30.0
                )
                response.raise_for_status()
                
                logger.info(f"Successfully deleted bot: {bot_id}")
                return True
                
        except httpx.HTTPError as e:
            logger.error(f"Failed to delete bot: {e}")
            return False
    
    async def get_transcript(self, bot_id: str) -> Optional[Dict[str, Any]]:
        """Get transcript data from a bot"""
        try:
            bot_data = await self.get_bot_status(bot_id)
            
            # Check if there are recordings with transcripts
            recordings = bot_data.get('recordings', [])
            if not recordings:
                return None
            
            for recording in recordings:
                media_shortcuts = recording.get('media_shortcuts', {})
                transcript = media_shortcuts.get('transcript')
                
                if transcript and transcript.get('data', {}).get('download_url'):
                    download_url = transcript['data']['download_url']
                    
                    # Download the actual transcript
                    async with httpx.AsyncClient() as client:
                        transcript_response = await client.get(download_url, timeout=30.0)
                        transcript_response.raise_for_status()
                        
                        return {
                            'transcript_id': transcript.get('id'),
                            'bot_id': bot_id,
                            'data': transcript_response.json(),
                            'recording_id': recording.get('id'),
                            'provider': transcript.get('provider', {})
                        }
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to get transcript: {e}")
            return None
    
    async def list_bots(self, limit: int = 50) -> Dict[str, Any]:
        """List all bots"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.api_url}/bot/",
                    headers=self.headers,
                    params={"limit": limit},
                    timeout=30.0
                )
                response.raise_for_status()
                
                return response.json()
                
        except httpx.HTTPError as e:
            logger.error(f"Failed to list bots: {e}")
            raise Exception(f"Failed to list bots: {str(e)}")
    
    def format_transcript_for_ui(self, transcript_data: list) -> Dict[str, Any]:
        """Format raw transcript data for frontend consumption"""
        formatted_transcript = []
        
        for segment in transcript_data:
            participant = segment.get('participant', {})
            words = segment.get('words', [])
            
            for word_group in words:
                formatted_transcript.append({
                    'speaker_name': participant.get('name', 'Unknown'),
                    'speaker_id': participant.get('id'),
                    'content': word_group.get('text', ''),
                    'start_time': word_group.get('start_timestamp', {}).get('relative', 0),
                    'end_time': word_group.get('end_timestamp', {}).get('relative', 0),
                    'absolute_start': word_group.get('start_timestamp', {}).get('absolute'),
                    'absolute_end': word_group.get('end_timestamp', {}).get('absolute'),
                    'is_host': participant.get('is_host', False),
                    'platform': participant.get('platform', 'unknown')
                })
        
        # Sort by start time
        formatted_transcript.sort(key=lambda x: x['start_time'])
        
        # Generate summary stats
        total_duration = max([t['end_time'] for t in formatted_transcript]) if formatted_transcript else 0
        speakers = list(set([t['speaker_name'] for t in formatted_transcript]))
        
        return {
            'transcript': formatted_transcript,
            'summary': {
                'total_duration_seconds': total_duration,
                'speaker_count': len(speakers),
                'speakers': speakers,
                'total_segments': len(formatted_transcript)
            }
        }
