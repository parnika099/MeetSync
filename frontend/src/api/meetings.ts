import axios from 'axios'
import {
  MOCK_MEETINGS_RESPONSE,
  getMockMeeting,
  getMockTranscription,
  getMockAnalysis,
  getMockBotStatus,
} from './mockData'

const API_BASE_URL = '/api'

export interface Meeting {
  id: string
  title: string
  meeting_url: string
  platform: string
  bot_id?: string
  status: string
  bot_status?: string
  created_at: string
  started_at?: string
  ended_at?: string
  bot_joined_at?: string
}

export interface CreateMeetingRequest {
  title: string
  meeting_url: string
}

export interface MeetingListResponse {
  meetings: Meeting[]
  total: number
}

export interface BotStatusResponse {
  bot_id: string
  status: string
  is_connected: boolean
  error?: string
}

export interface TranscriptionSegment {
  speaker_name: string
  speaker_id?: string
  content: string
  start_time: number
  end_time: number
  absolute_start?: string
  absolute_end?: string
  is_host: boolean
  platform: string
}

export interface TranscriptionSummary {
  total_duration_seconds: number
  speaker_count: number
  speakers: string[]
  total_segments: number
}

export interface TranscriptionResponse {
  id: string
  meeting_id: string
  bot_id: string
  status: string
  transcript: TranscriptionSegment[]
  summary: TranscriptionSummary
  created_at: string
  updated_at: string
}

export interface AnalysisResponse {
  id: string
  meeting_id: string
  analysis_type: string
  title: string
  content: string
  metadata?: any
  created_at: string
}

// API functions
export const createMeeting = async (data: CreateMeetingRequest): Promise<Meeting> => {
  const response = await axios.post(`${API_BASE_URL}/meetings/`, data)
  return response.data
}

export const getMeetings = async (params?: {
  skip?: number
  limit?: number
  status?: string
}): Promise<MeetingListResponse> => {
  try {
    const response = await axios.get(`${API_BASE_URL}/meetings/`, { params })
    return response.data
  } catch {
    return MOCK_MEETINGS_RESPONSE
  }
}

export const getMeeting = async (meetingId: string): Promise<Meeting> => {
  try {
    const response = await axios.get(`${API_BASE_URL}/meetings/${meetingId}`)
    return response.data
  } catch {
    const mock = getMockMeeting(meetingId)
    if (mock) return mock
    throw new Error('Meeting not found')
  }
}

export const getBotStatus = async (meetingId: string): Promise<BotStatusResponse> => {
  try {
    const response = await axios.get(`${API_BASE_URL}/meetings/${meetingId}/bot-status`)
    return response.data
  } catch {
    return getMockBotStatus(meetingId)
  }
}

export const stopBot = async (meetingId: string): Promise<{ message: string }> => {
  const response = await axios.post(`${API_BASE_URL}/meetings/${meetingId}/stop-bot`)
  return response.data
}

export const deleteMeeting = async (meetingId: string): Promise<{ message: string }> => {
  const response = await axios.delete(`${API_BASE_URL}/meetings/${meetingId}`)
  return response.data
}

export const getTranscription = async (meetingId: string): Promise<TranscriptionResponse | null> => {
  try {
    const response = await axios.get(`${API_BASE_URL}/transcriptions/meeting/${meetingId}`)
    return response.data
  } catch (error: any) {
    if (error.response?.status === 404) return null
    const mock = getMockTranscription(meetingId)
    if (mock) return mock
    return null
  }
}

export const refreshTranscription = async (meetingId: string): Promise<{ message: string }> => {
  const response = await axios.post(`${API_BASE_URL}/transcriptions/meeting/${meetingId}/refresh`)
  return response.data
}

export const getAnalysis = async (meetingId: string, type?: string): Promise<AnalysisResponse[]> => {
  try {
    const params = type ? { analysis_type: type } : {}
    const response = await axios.get(`${API_BASE_URL}/transcriptions/meeting/${meetingId}/analysis`, { params })
    return response.data
  } catch {
    return getMockAnalysis(meetingId)
  }
}

export const generateSummary = async (meetingId: string): Promise<{ message: string }> => {
  const response = await axios.post(`${API_BASE_URL}/transcriptions/meeting/${meetingId}/generate-summary`)
  return response.data
}
