import React from 'react'
import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { formatDistanceToNow } from 'date-fns'
import { Video, Calendar, Users, Clock, ExternalLink } from 'lucide-react'

import { getMeetings, Meeting } from '../api/meetings'
import { getStatusColor, getStatusText, detectPlatform } from '../utils/meetingUtils'

const MeetingsListPage: React.FC = () => {
  const { data, isLoading, error } = useQuery({
    queryKey: ['meetings'],
    queryFn: () => getMeetings({ limit: 50 })
  })

  if (isLoading) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-8">
        <div className="animate-pulse">
          <div className="h-8 bg-gray-200 rounded w-1/4 mb-8"></div>
          <div className="space-y-4">
            {[1, 2, 3].map((i) => (
              <div key={i} className="bg-white rounded-lg p-6 shadow-sm">
                <div className="h-6 bg-gray-200 rounded w-1/3 mb-2"></div>
                <div className="h-4 bg-gray-200 rounded w-1/2 mb-4"></div>
                <div className="flex space-x-4">
                  <div className="h-4 bg-gray-200 rounded w-20"></div>
                  <div className="h-4 bg-gray-200 rounded w-24"></div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-8">
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <p className="text-red-800">Failed to load meetings</p>
        </div>
      </div>
    )
  }

  const meetings = data?.meetings || []

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">
          All Meetings
        </h1>
        <p className="text-gray-600">
          View and manage your recorded meetings
        </p>
      </div>

      {meetings.length === 0 ? (
        <div className="text-center py-12">
          <Video className="h-12 w-12 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            No meetings yet
          </h3>
          <p className="text-gray-600 mb-4">
            Create your first meeting to get started with AI transcription
          </p>
          <Link
            to="/"
            className="inline-flex items-center px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
          >
            Create Meeting
          </Link>
        </div>
      ) : (
        <div className="space-y-4">
          {meetings.map((meeting) => (
            <MeetingCard key={meeting.id} meeting={meeting} />
          ))}
        </div>
      )}
    </div>
  )
}

const MeetingCard: React.FC<{ meeting: Meeting }> = ({ meeting }) => {
  const platform = detectPlatform(meeting.meeting_url)
  const createdDate = new Date(meeting.created_at)

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 hover:shadow-md transition-shadow">
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <div className="flex items-center space-x-3 mb-2">
            <h3 className="text-lg font-semibold text-gray-900">
              <Link 
                to={`/meetings/${meeting.id}`}
                className="hover:text-blue-600 transition-colors"
              >
                {meeting.title}
              </Link>
            </h3>
            <span className={`status-badge ${getStatusColor(meeting.status)}`}>
              {getStatusText(meeting.status)}
            </span>
          </div>

          <div className="flex items-center space-x-6 text-sm text-gray-600 mb-3">
            <div className="flex items-center space-x-1">
              <Calendar className="h-4 w-4" />
              <span>{formatDistanceToNow(createdDate, { addSuffix: true })}</span>
            </div>
            
            {platform && (
              <div className="flex items-center space-x-1">
                <Video className="h-4 w-4" />
                <span>{platform}</span>
              </div>
            )}

            {meeting.bot_id && (
              <div className="flex items-center space-x-1">
                <Users className="h-4 w-4" />
                <span>Bot ID: {meeting.bot_id.substring(0, 8)}...</span>
              </div>
            )}
          </div>

          <div className="text-sm text-gray-500">
            <div className="flex items-center space-x-1">
              <ExternalLink className="h-3 w-3" />
              <span className="truncate">{meeting.meeting_url}</span>
            </div>
          </div>
        </div>

        <div className="flex items-center space-x-2">
          <Link
            to={`/meetings/${meeting.id}`}
            className="btn btn-primary text-sm"
          >
            View Details
          </Link>
        </div>
      </div>

      {meeting.started_at && meeting.ended_at && (
        <div className="mt-4 pt-4 border-t border-gray-200">
          <div className="flex items-center text-sm text-gray-600">
            <Clock className="h-4 w-4 mr-1" />
            <span>
              Duration: {Math.round(
                (new Date(meeting.ended_at).getTime() - new Date(meeting.started_at).getTime()) / 1000 / 60
              )} minutes
            </span>
          </div>
        </div>
      )}
    </div>
  )
}

export default MeetingsListPage
