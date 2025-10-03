import React, { useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { 
  ArrowLeft, 
  RefreshCw, 
  StopCircle, 
  FileText, 
  Users, 
  Clock,
  Download,
  Loader2,
  Volume2
} from 'lucide-react'

import { 
  getMeeting, 
  getBotStatus, 
  stopBot, 
  getTranscription, 
  refreshTranscription,
  generateSummary,
  getAnalysis
} from '../api/meetings'
import { getStatusColor, getStatusText, formatDuration, formatTimestamp } from '../utils/meetingUtils'

const MeetingPage: React.FC = () => {
  const { meetingId } = useParams<{ meetingId: string }>()
  const [selectedTab, setSelectedTab] = useState<'transcript' | 'analysis'>('transcript')
  const queryClient = useQueryClient()

  // Queries
  const { data: meeting, isLoading: meetingLoading } = useQuery({
    queryKey: ['meeting', meetingId],
    queryFn: () => getMeeting(meetingId!),
    enabled: !!meetingId,
    refetchInterval: 5000 // Refresh every 5 seconds to update status
  })

  const { data: botStatus } = useQuery({
    queryKey: ['botStatus', meetingId],
    queryFn: () => getBotStatus(meetingId!),
    enabled: !!meetingId && !!meeting?.bot_id,
    refetchInterval: 3000
  })

  const { data: transcription, isLoading: transcriptionLoading } = useQuery({
    queryKey: ['transcription', meetingId],
    queryFn: () => getTranscription(meetingId!),
    enabled: !!meetingId,
    refetchInterval: 10000 // Check for new transcription data
  })

  const { data: analysis } = useQuery({
    queryKey: ['analysis', meetingId],
    queryFn: () => getAnalysis(meetingId!),
    enabled: !!meetingId
  })

  // Mutations
  const stopBotMutation = useMutation({
    mutationFn: () => stopBot(meetingId!),
    onSuccess: () => {
      toast.success('Bot stopped successfully')
      queryClient.invalidateQueries({ queryKey: ['meeting', meetingId] })
      queryClient.invalidateQueries({ queryKey: ['botStatus', meetingId] })
    },
    onError: () => {
      toast.error('Failed to stop bot')
    }
  })

  const refreshTranscriptionMutation = useMutation({
    mutationFn: () => refreshTranscription(meetingId!),
    onSuccess: () => {
      toast.success('Transcription refresh started')
      // Refresh queries after a delay
      setTimeout(() => {
        queryClient.invalidateQueries({ queryKey: ['transcription', meetingId] })
      }, 2000)
    },
    onError: () => {
      toast.error('Failed to refresh transcription')
    }
  })

  const generateSummaryMutation = useMutation({
    mutationFn: () => generateSummary(meetingId!),
    onSuccess: () => {
      toast.success('Summary generation started')
      setTimeout(() => {
        queryClient.invalidateQueries({ queryKey: ['analysis', meetingId] })
      }, 3000)
    },
    onError: () => {
      toast.error('Failed to generate summary')
    }
  })

  if (meetingLoading) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-8">
        <div className="animate-pulse">
          <div className="h-8 bg-gray-200 rounded w-1/4 mb-8"></div>
          <div className="bg-white rounded-lg p-6 shadow-sm mb-8">
            <div className="h-6 bg-gray-200 rounded w-1/3 mb-4"></div>
            <div className="h-4 bg-gray-200 rounded w-1/2"></div>
          </div>
        </div>
      </div>
    )
  }

  if (!meeting) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-8">
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <p className="text-red-800">Meeting not found</p>
        </div>
      </div>
    )
  }

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center space-x-4 mb-4">
          <Link to="/meetings" className="text-gray-600 hover:text-gray-900">
            <ArrowLeft className="h-5 w-5" />
          </Link>
          <h1 className="text-3xl font-bold text-gray-900">{meeting.title}</h1>
          <span className={`status-badge ${getStatusColor(meeting.status)}`}>
            {getStatusText(meeting.status)}
          </span>
        </div>
        
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-6 text-sm text-gray-600">
            <div className="flex items-center space-x-1">
              <Clock className="h-4 w-4" />
              <span>Created {new Date(meeting.created_at).toLocaleString()}</span>
            </div>
            {meeting.bot_id && (
              <div className="flex items-center space-x-1">
                <Users className="h-4 w-4" />
                <span>Bot: {meeting.bot_id.substring(0, 8)}...</span>
              </div>
            )}
          </div>

          <div className="flex items-center space-x-2">
            {transcription && (
              <button
                onClick={() => refreshTranscriptionMutation.mutate()}
                disabled={refreshTranscriptionMutation.isPending}
                className="btn btn-secondary text-sm flex items-center space-x-1"
              >
                <RefreshCw className={`h-4 w-4 ${refreshTranscriptionMutation.isPending ? 'animate-spin' : ''}`} />
                <span>Refresh</span>
              </button>
            )}
            
            {meeting.status === 'recording' && (
              <button
                onClick={() => stopBotMutation.mutate()}
                disabled={stopBotMutation.isPending}
                className="btn btn-danger text-sm flex items-center space-x-1"
              >
                <StopCircle className="h-4 w-4" />
                <span>Stop Recording</span>
              </button>
            )}
          </div>
        </div>
      </div>

      {/* Bot Status */}
      {botStatus && (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4 mb-8">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className={`w-3 h-3 rounded-full ${
                botStatus.is_connected ? 'bg-green-500' : 'bg-gray-400'
              }`} />
              <span className="font-medium">
                Bot Status: {getStatusText(botStatus.status)}
              </span>
            </div>
            {botStatus.error && (
              <span className="text-sm text-red-600">{botStatus.error}</span>
            )}
          </div>
        </div>
      )}

      {/* Tabs */}
      <div className="mb-6">
        <div className="border-b border-gray-200">
          <nav className="-mb-px flex space-x-8">
            <button
              onClick={() => setSelectedTab('transcript')}
              className={`py-2 px-1 border-b-2 font-medium text-sm ${
                selectedTab === 'transcript'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              <div className="flex items-center space-x-2">
                <Volume2 className="h-4 w-4" />
                <span>Transcription</span>
              </div>
            </button>
            <button
              onClick={() => setSelectedTab('analysis')}
              className={`py-2 px-1 border-b-2 font-medium text-sm ${
                selectedTab === 'analysis'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              <div className="flex items-center space-x-2">
                <FileText className="h-4 w-4" />
                <span>Analysis & Summary</span>
              </div>
            </button>
          </nav>
        </div>
      </div>

      {/* Content */}
      {selectedTab === 'transcript' && (
        <TranscriptView 
          transcription={transcription} 
          isLoading={transcriptionLoading}
          meetingId={meetingId!}
        />
      )}

      {selectedTab === 'analysis' && (
        <AnalysisView 
          analysis={analysis || []}
          transcription={transcription}
          onGenerateSummary={() => generateSummaryMutation.mutate()}
          isGenerating={generateSummaryMutation.isPending}
        />
      )}
    </div>
  )
}

const TranscriptView: React.FC<{
  transcription: any
  isLoading: boolean
  meetingId: string
}> = ({ transcription, isLoading }) => {
  if (isLoading) {
    return (
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-8">
        <div className="flex items-center justify-center">
          <Loader2 className="h-6 w-6 animate-spin text-blue-600" />
          <span className="ml-2">Loading transcription...</span>
        </div>
      </div>
    )
  }

  if (!transcription) {
    return (
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-8 text-center">
        <Volume2 className="h-12 w-12 text-gray-400 mx-auto mb-4" />
        <h3 className="text-lg font-medium text-gray-900 mb-2">No transcription yet</h3>
        <p className="text-gray-600">
          Transcription will appear here once the meeting starts and the bot begins recording.
        </p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Summary Stats */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h3 className="text-lg font-semibold mb-4">Meeting Summary</h3>
        <div className="grid grid-cols-4 gap-4 text-center">
          <div>
            <div className="text-2xl font-bold text-blue-600">
              {formatDuration(transcription.summary.total_duration_seconds)}
            </div>
            <div className="text-sm text-gray-600">Duration</div>
          </div>
          <div>
            <div className="text-2xl font-bold text-green-600">
              {transcription.summary.speaker_count}
            </div>
            <div className="text-sm text-gray-600">Speakers</div>
          </div>
          <div>
            <div className="text-2xl font-bold text-purple-600">
              {transcription.summary.total_segments}
            </div>
            <div className="text-sm text-gray-600">Segments</div>
          </div>
          <div>
            <div className="text-2xl font-bold text-orange-600">
              {transcription.summary.speakers.join(', ').substring(0, 20)}...
            </div>
            <div className="text-sm text-gray-600">Participants</div>
          </div>
        </div>
      </div>

      {/* Transcript */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="p-6 border-b border-gray-200">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-semibold">Full Transcript</h3>
            <button className="btn btn-secondary text-sm flex items-center space-x-1">
              <Download className="h-4 w-4" />
              <span>Export</span>
            </button>
          </div>
        </div>
        
        <div className="p-6 max-h-96 overflow-y-auto">
          <div className="space-y-4">
            {transcription.transcript.map((segment: any, index: number) => (
              <div key={index} className="flex space-x-3">
                <div className="flex-shrink-0">
                  <div className="text-xs text-gray-500 font-mono">
                    {formatTimestamp(segment.start_time)}
                  </div>
                </div>
                <div className="flex-1">
                  <div className="flex items-center space-x-2 mb-1">
                    <span className="font-semibold text-sm text-gray-900">
                      {segment.speaker_name}
                    </span>
                    {segment.is_host && (
                      <span className="px-1.5 py-0.5 text-xs bg-blue-100 text-blue-800 rounded">
                        Host
                      </span>
                    )}
                  </div>
                  <p className="text-gray-800">{segment.content}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}

const AnalysisView: React.FC<{
  analysis: any[]
  transcription: any
  onGenerateSummary: () => void
  isGenerating: boolean
}> = ({ analysis, transcription, onGenerateSummary, isGenerating }) => {
  const summaryAnalysis = analysis.find(a => a.analysis_type === 'summary')

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold">AI-Generated Summary</h3>
          {transcription && (
            <button
              onClick={onGenerateSummary}
              disabled={isGenerating}
              className="btn btn-primary text-sm flex items-center space-x-1"
            >
              {isGenerating ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <FileText className="h-4 w-4" />
              )}
              <span>{summaryAnalysis ? 'Regenerate' : 'Generate'} Summary</span>
            </button>
          )}
        </div>

        {summaryAnalysis ? (
          <div className="prose max-w-none">
            <div className="whitespace-pre-wrap text-gray-800">
              {summaryAnalysis.content}
            </div>
            <div className="mt-4 text-xs text-gray-500">
              Generated {new Date(summaryAnalysis.created_at).toLocaleString()}
            </div>
          </div>
        ) : (
          <div className="text-center py-8">
            <FileText className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <h4 className="text-lg font-medium text-gray-900 mb-2">
              No summary available
            </h4>
            <p className="text-gray-600 mb-4">
              {transcription 
                ? 'Generate an AI summary of this meeting'
                : 'A transcription is required to generate a summary'
              }
            </p>
          </div>
        )}
      </div>

      {/* Future: Action Items, Key Points, etc. */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h3 className="text-lg font-semibold mb-4">Action Items</h3>
        <div className="text-center py-8">
          <p className="text-gray-600">Action item extraction coming soon...</p>
        </div>
      </div>
    </div>
  )
}

export default MeetingPage
