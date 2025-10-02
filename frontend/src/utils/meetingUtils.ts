/**
 * Detect meeting platform from URL
 */
export const detectPlatform = (url: string): string | null => {
  if (!url) return null
  
  const lowerUrl = url.toLowerCase()
  
  if (lowerUrl.includes('meet.google.com')) {
    return 'Google Meet'
  }
  
  if (lowerUrl.includes('zoom.us')) {
    return 'Zoom'
  }
  
  if (lowerUrl.includes('teams.microsoft.com')) {
    return 'Microsoft Teams'
  }
  
  return null
}

/**
 * Format duration from seconds to human readable format
 */
export const formatDuration = (seconds: number): string => {
  if (seconds < 60) {
    return `${Math.round(seconds)}s`
  }
  
  const minutes = Math.floor(seconds / 60)
  const remainingSeconds = Math.round(seconds % 60)
  
  if (minutes < 60) {
    return remainingSeconds > 0 ? `${minutes}m ${remainingSeconds}s` : `${minutes}m`
  }
  
  const hours = Math.floor(minutes / 60)
  const remainingMinutes = minutes % 60
  
  return `${hours}h ${remainingMinutes}m`
}

/**
 * Format timestamp to time string (e.g., "1:23")
 */
export const formatTimestamp = (seconds: number): string => {
  const minutes = Math.floor(seconds / 60)
  const remainingSeconds = Math.floor(seconds % 60)
  
  return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`
}

/**
 * Get status badge color based on meeting/bot status
 */
export const getStatusColor = (status: string): string => {
  switch (status.toLowerCase()) {
    case 'created':
      return 'bg-gray-100 text-gray-800'
    case 'bot_joining':
      return 'bg-yellow-100 text-yellow-800'
    case 'recording':
    case 'connected':
      return 'bg-green-100 text-green-800'
    case 'completed':
      return 'bg-blue-100 text-blue-800'
    case 'error':
      return 'bg-red-100 text-red-800'
    default:
      return 'bg-gray-100 text-gray-800'
  }
}

/**
 * Get human-readable status text
 */
export const getStatusText = (status: string): string => {
  switch (status.toLowerCase()) {
    case 'created':
      return 'Created'
    case 'bot_joining':
      return 'Bot Joining'
    case 'recording':
      return 'Recording'
    case 'completed':
      return 'Completed'
    case 'error':
      return 'Error'
    case 'connected':
      return 'Connected'
    case 'connecting':
      return 'Connecting'
    case 'disconnected':
      return 'Disconnected'
    default:
      return status.charAt(0).toUpperCase() + status.slice(1)
  }
}

/**
 * Validate meeting URL format
 */
export const isValidMeetingUrl = (url: string): boolean => {
  try {
    const urlObj = new URL(url)
    const hostname = urlObj.hostname.toLowerCase()
    
    return (
      hostname.includes('meet.google.com') ||
      hostname.includes('zoom.us') ||
      hostname.includes('teams.microsoft.com')
    )
  } catch {
    return false
  }
}

/**
 * Extract meeting ID from URL (simplified)
 */
export const extractMeetingId = (url: string): string | null => {
  try {
    if (url.includes('meet.google.com')) {
      const match = url.match(/meet\.google\.com\/([a-z0-9-]+)/i)
      return match ? match[1] : null
    }
    
    if (url.includes('zoom.us')) {
      const match = url.match(/zoom\.us\/j\/(\d+)/i)
      return match ? match[1] : null
    }
    
    if (url.includes('teams.microsoft.com')) {
      // Teams URLs are more complex, return a simplified ID
      return btoa(url).substring(0, 10)
    }
    
    return null
  } catch {
    return null
  }
}
