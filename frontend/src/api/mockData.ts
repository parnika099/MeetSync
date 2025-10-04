import type { Meeting, MeetingListResponse, TranscriptionResponse, AnalysisResponse } from './meetings'

const now = new Date()
const twoHoursAgo = new Date(now.getTime() - 2 * 60 * 60 * 1000)
const thirtyMinsAgo = new Date(now.getTime() - 30 * 60 * 1000)

export const MOCK_MEETINGS: Meeting[] = [
  {
    id: 'seed-meeting-1',
    title: 'Team Standup',
    meeting_url: 'https://meet.google.com/abc-def-ghi',
    platform: 'google_meet',
    bot_id: 'mock-bot-standup',
    status: 'completed',
    bot_status: 'connected',
    created_at: twoHoursAgo.toISOString(),
    started_at: twoHoursAgo.toISOString(),
    ended_at: new Date(twoHoursAgo.getTime() + 15 * 60 * 1000).toISOString(),
    bot_joined_at: twoHoursAgo.toISOString(),
  },
  {
    id: 'seed-meeting-2',
    title: 'Sprint Planning',
    meeting_url: 'https://zoom.us/j/1234567890',
    platform: 'zoom',
    bot_id: 'mock-bot-sprint',
    status: 'recording',
    bot_status: 'connected',
    created_at: thirtyMinsAgo.toISOString(),
    started_at: new Date(thirtyMinsAgo.getTime() + 5 * 60 * 1000).toISOString(),
    bot_joined_at: new Date(thirtyMinsAgo.getTime() + 6 * 60 * 1000).toISOString(),
  },
  {
    id: 'seed-meeting-3',
    title: 'Product Review',
    meeting_url: 'https://teams.microsoft.com/l/meetup-join/19%3ameeting_xxx',
    platform: 'microsoft_teams',
    status: 'created',
    created_at: now.toISOString(),
  },
]

export const MOCK_MEETINGS_RESPONSE: MeetingListResponse = {
  meetings: MOCK_MEETINGS,
  total: MOCK_MEETINGS.length,
}

export const MOCK_TRANSCRIPTION: TranscriptionResponse = {
  id: 'seed-transcription-1',
  meeting_id: 'seed-meeting-1',
  bot_id: 'mock-bot-standup',
  status: 'completed',
  transcript: [
    { speaker_name: 'Alex', content: 'Welcome everyone to the standup.', start_time: 0, end_time: 2.1, is_host: true, platform: 'google_meet' },
    { speaker_name: 'Alex', content: "Let's go around and share updates.", start_time: 2.5, end_time: 5.0, is_host: true, platform: 'google_meet' },
    { speaker_name: 'Jordan', content: 'I finished the API integration for the auth flow.', start_time: 6.0, end_time: 9.2, is_host: false, platform: 'google_meet' },
    { speaker_name: 'Jordan', content: "Next I'll work on the frontend login page.", start_time: 9.5, end_time: 12.0, is_host: false, platform: 'google_meet' },
    { speaker_name: 'Sam', content: "I'm still debugging the WebSocket reconnection issue.", start_time: 13.0, end_time: 16.5, is_host: false, platform: 'google_meet' },
    { speaker_name: 'Sam', content: 'Should be done by tomorrow.', start_time: 17.0, end_time: 18.2, is_host: false, platform: 'google_meet' },
  ],
  summary: {
    total_duration_seconds: 18.2,
    speaker_count: 3,
    speakers: ['Alex', 'Jordan', 'Sam'],
    total_segments: 6,
  },
  created_at: twoHoursAgo.toISOString(),
  updated_at: twoHoursAgo.toISOString(),
}

export const MOCK_ANALYSIS: AnalysisResponse[] = [
  {
    id: 'seed-analysis-1',
    meeting_id: 'seed-meeting-1',
    analysis_type: 'summary',
    title: 'AI-Generated Meeting Summary',
    content: `**Meeting Summary**

**Duration:** 0.3 minutes
**Participants:** Alex, Jordan, Sam
**Total Segments:** 6

**Key Discussion Points:**

1. Alex: Welcome everyone to the standup. Let's go around and share updates....
2. Jordan: I finished the API integration for the auth flow. Next I'll work on the frontend....
3. Sam: I'm still debugging the WebSocket reconnection issue. Should be done by tomorrow....`,
    created_at: twoHoursAgo.toISOString(),
  },
]

export function getMockMeeting(id: string): Meeting | undefined {
  return MOCK_MEETINGS.find((m) => m.id === id)
}

export function getMockTranscription(meetingId: string): TranscriptionResponse | null {
  if (meetingId === 'seed-meeting-1') return MOCK_TRANSCRIPTION
  return null
}

export function getMockAnalysis(meetingId: string): AnalysisResponse[] {
  if (meetingId === 'seed-meeting-1') return MOCK_ANALYSIS
  return []
}

export function getMockBotStatus(meetingId: string) {
  const meeting = getMockMeeting(meetingId)
  if (!meeting?.bot_id) return { bot_id: '', status: 'not_joined', is_connected: false }
  return {
    bot_id: meeting.bot_id,
    status: meeting.status === 'recording' ? 'bot_connected' : 'bot_connected',
    is_connected: true,
  }
}
