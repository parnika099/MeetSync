import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useMutation } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { Video, Plus, Loader2, CheckCircle, AlertCircle } from 'lucide-react'

import { createMeeting } from '../api/meetings'
import { detectPlatform } from '../utils/meetingUtils'

const HomePage: React.FC = () => {
  const [meetingUrl, setMeetingUrl] = useState('')
  const [title, setTitle] = useState('')
  const navigate = useNavigate()

  const createMeetingMutation = useMutation({
    mutationFn: createMeeting,
    onSuccess: (data) => {
      toast.success('Meeting created successfully! Bot is joining...')
      navigate(`/meetings/${data.id}`)
    },
    onError: (error: any) => {
      toast.error(error.message || 'Failed to create meeting')
    }
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!meetingUrl.trim()) {
      toast.error('Please enter a meeting URL')
      return
    }

    if (!title.trim()) {
      toast.error('Please enter a meeting title')
      return
    }

    const platform = detectPlatform(meetingUrl)
    if (!platform) {
      toast.error('Please enter a valid meeting URL (Google Meet, Zoom, or Microsoft Teams)')
      return
    }

    createMeetingMutation.mutate({
      title: title.trim(),
      meeting_url: meetingUrl.trim()
    })
  }

  const platform = detectPlatform(meetingUrl)

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-indigo-50">
      <div className="max-w-4xl mx-auto px-4 py-16">
        {/* Hero Section */}
        <div className="text-center mb-12">
          <Video className="h-16 w-16 text-blue-600 mx-auto mb-6" />
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            AI-Powered Meeting Minutes
          </h1>
          <p className="text-xl text-gray-600 mb-8">
            Join any meeting with our AI bot to get real-time transcriptions, 
            summaries, and action items automatically.
          </p>
        </div>

        {/* Main Form */}
        <div className="max-w-2xl mx-auto">
          <div className="bg-white rounded-2xl shadow-xl p-8">
            <h2 className="text-2xl font-semibold text-gray-900 mb-6">
              Start Recording a Meeting
            </h2>
            
            <form onSubmit={handleSubmit} className="space-y-6">
              <div>
                <label htmlFor="title" className="block text-sm font-medium text-gray-700 mb-2">
                  Meeting Title
                </label>
                <input
                  type="text"
                  id="title"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="e.g., Team Standup, Client Meeting, Project Review"
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-colors"
                  disabled={createMeetingMutation.isPending}
                />
              </div>

              <div>
                <label htmlFor="meetingUrl" className="block text-sm font-medium text-gray-700 mb-2">
                  Meeting URL
                </label>
                <input
                  type="url"
                  id="meetingUrl"
                  value={meetingUrl}
                  onChange={(e) => setMeetingUrl(e.target.value)}
                  placeholder="https://meet.google.com/abc-def-ghi"
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-colors"
                  disabled={createMeetingMutation.isPending}
                />
                
                {/* Platform Detection */}
                {meetingUrl && (
                  <div className="mt-3 flex items-center space-x-2">
                    {platform ? (
                      <>
                        <CheckCircle className="h-5 w-5 text-green-500" />
                        <span className="text-sm text-green-600">
                          {platform.charAt(0).toUpperCase() + platform.slice(1)} meeting detected
                        </span>
                      </>
                    ) : (
                      <>
                        <AlertCircle className="h-5 w-5 text-amber-500" />
                        <span className="text-sm text-amber-600">
                          Please enter a valid meeting URL
                        </span>
                      </>
                    )}
                  </div>
                )}
              </div>

              <button
                type="submit"
                disabled={createMeetingMutation.isPending || !platform}
                className="w-full bg-blue-600 text-white py-3 px-6 rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors font-medium flex items-center justify-center space-x-2"
              >
                {createMeetingMutation.isPending ? (
                  <>
                    <Loader2 className="h-5 w-5 animate-spin" />
                    <span>Creating Meeting...</span>
                  </>
                ) : (
                  <>
                    <Plus className="h-5 w-5" />
                    <span>Join Meeting with AI Bot</span>
                  </>
                )}
              </button>
            </form>
          </div>
        </div>

        {/* Features Section */}
        <div className="mt-16">
          <h3 className="text-2xl font-semibold text-center text-gray-900 mb-8">
            What You'll Get
          </h3>
          
          <div className="grid md:grid-cols-3 gap-8">
            <div className="text-center p-6 bg-white rounded-xl shadow-md">
              <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center mx-auto mb-4">
                <Video className="h-6 w-6 text-blue-600" />
              </div>
              <h4 className="text-lg font-semibold text-gray-900 mb-2">
                Real-time Transcription
              </h4>
              <p className="text-gray-600">
                Get accurate, live transcriptions as your meeting progresses
              </p>
            </div>

            <div className="text-center p-6 bg-white rounded-xl shadow-md">
              <div className="w-12 h-12 bg-green-100 rounded-lg flex items-center justify-center mx-auto mb-4">
                <CheckCircle className="h-6 w-6 text-green-600" />
              </div>
              <h4 className="text-lg font-semibold text-gray-900 mb-2">
                AI Summary
              </h4>
              <p className="text-gray-600">
                Automatically generated summaries and key discussion points
              </p>
            </div>

            <div className="text-center p-6 bg-white rounded-xl shadow-md">
              <div className="w-12 h-12 bg-purple-100 rounded-lg flex items-center justify-center mx-auto mb-4">
                <Plus className="h-6 w-6 text-purple-600" />
              </div>
              <h4 className="text-lg font-semibold text-gray-900 mb-2">
                Action Items
              </h4>
              <p className="text-gray-600">
                Extract action items and follow-ups automatically
              </p>
            </div>
          </div>
        </div>

        {/* Supported Platforms */}
        <div className="mt-16 text-center">
          <h3 className="text-lg font-medium text-gray-900 mb-4">
            Supported Platforms
          </h3>
          <div className="flex justify-center items-center space-x-8 text-sm text-gray-600">
            <span>Google Meet</span>
            <span>•</span>
            <span>Zoom</span>
            <span>•</span>
            <span>Microsoft Teams</span>
          </div>
        </div>
      </div>
    </div>
  )
}

export default HomePage
