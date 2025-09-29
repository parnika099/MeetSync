import axios from 'axios';
import { MeetingIntegration, MeetingCredentials, BotJoinOptions, BotStatus, MeetingInfo } from '../base/MeetingIntegration';
import { logger } from '../../utils/logger';

export class ZoomIntegration extends MeetingIntegration {
  private readonly API_BASE_URL = 'https://api.zoom.us/v2';
  private readonly ZOOM_URL_REGEX = /^https:\/\/([\w-]+\.)?zoom\.us\/j\/\d+(\?pwd=[\w-]+)?$/i;

  constructor(credentials: MeetingCredentials) {
    super(credentials, 'ZOOM');
  }

  async joinMeeting(options: BotJoinOptions): Promise<{ botId: string; status: BotStatus }> {
    try {
      logger.info(`Joining Zoom meeting: ${options.meetingUrl}`);
      
      if (!this.validateMeetingUrl(options.meetingUrl)) {
        throw new Error('Invalid Zoom meeting URL format');
      }

      const meetingId = this.extractMeetingId(options.meetingUrl);
      const response = await this.sendBotJoinRequest({
        ...options,
        meetingId
      });
      
      return {
        botId: response.bot_id,
        status: {
          isJoined: true,
          joinedAt: new Date(),
          status: 'connected'
        }
      };
    } catch (error) {
      logger.error('Failed to join Zoom meeting:', error);
      throw error;
    }
  }

  async leaveMeeting(botId: string): Promise<void> {
    try {
      logger.info(`Leaving Zoom meeting with bot ID: ${botId}`);
      
      await this.sendBotLeaveRequest(botId);
      
      logger.info('Successfully left Zoom meeting');
    } catch (error) {
      logger.error('Failed to leave Zoom meeting:', error);
      throw error;
    }
  }

  async getBotStatus(botId: string): Promise<BotStatus> {
    try {
      const response = await this.getBotStatusFromService(botId);
      
      return {
        isJoined: response.is_connected,
        joinedAt: response.joined_at ? new Date(response.joined_at) : undefined,
        status: response.status,
        error: response.error
      };
    } catch (error) {
      logger.error('Failed to get Zoom bot status:', error);
      return {
        isJoined: false,
        status: 'error',
        error: error.message
      };
    }
  }

  async getMeetingInfo(meetingUrl: string): Promise<MeetingInfo> {
    const meetingId = this.extractMeetingId(meetingUrl);
    if (!meetingId) {
      throw new Error('Invalid meeting URL');
    }

    try {
      // In a real implementation, you would use Zoom API to get meeting details
      const response = await this.fetchMeetingDetails(meetingId);
      
      return {
        id: meetingId,
        title: response.topic || 'Zoom Meeting',
        scheduledAt: new Date(response.start_time),
        duration: response.duration,
        participants: response.participants || [],
        meetingUrl,
        platform: this.platform
      };
    } catch (error) {
      logger.error('Failed to fetch Zoom meeting info:', error);
      // Return basic info if API call fails
      return {
        id: meetingId,
        title: 'Zoom Meeting',
        scheduledAt: new Date(),
        participants: [],
        meetingUrl,
        platform: this.platform
      };
    }
  }

  validateMeetingUrl(url: string): boolean {
    return this.ZOOM_URL_REGEX.test(url);
  }

  extractMeetingId(url: string): string | null {
    const match = url.match(/\/j\/(\d+)/);
    return match ? match[1] : null;
  }

  getConfiguration(): Record<string, any> {
    return {
      platform: 'ZOOM',
      supportsRecording: true,
      supportsTranscription: true,
      supportsScreenSharing: true,
      maxParticipants: 1000,
      features: [
        'real-time-transcription',
        'participant-detection',
        'recording',
        'screen-capture',
        'breakout-rooms',
        'polls',
        'chat'
      ]
    };
  }

  setupEventHandlers(botId: string, callbacks: {
    onTranscriptionReceived?: (transcription: any) => void;
    onParticipantJoined?: (participant: any) => void;
    onParticipantLeft?: (participant: any) => void;
    onMeetingEnded?: () => void;
    onError?: (error: any) => void;
  }): void {
    logger.info(`Setting up event handlers for Zoom bot: ${botId}`);
    
    // Setup Zoom webhook endpoints for real-time events
    this.setupZoomWebhooks(botId, callbacks);
    
    // Mock implementation for demo
    this.simulateEventHandlers(callbacks);
  }

  private async sendBotJoinRequest(options: BotJoinOptions & { meetingId: string }): Promise<any> {
    // API call to meeting bot service for Zoom
    return {
      bot_id: `zoom_bot_${Date.now()}`,
      status: 'connecting',
      meeting_id: options.meetingId,
      meeting_url: options.meetingUrl
    };
  }

  private async sendBotLeaveRequest(botId: string): Promise<void> {
    logger.info(`Sending leave request for Zoom bot: ${botId}`);
  }

  private async getBotStatusFromService(botId: string): Promise<any> {
    return {
      is_connected: true,
      joined_at: new Date().toISOString(),
      status: 'connected'
    };
  }

  private async fetchMeetingDetails(meetingId: string): Promise<any> {
    // Mock Zoom API response
    return {
      topic: 'Team Standup Meeting',
      start_time: new Date().toISOString(),
      duration: 60,
      participants: []
    };
  }

  private setupZoomWebhooks(botId: string, callbacks: any): void {
    // Setup webhook endpoints for Zoom events
    // This would involve configuring Zoom app webhooks
    logger.info(`Setting up Zoom webhooks for bot: ${botId}`);
  }

  private simulateEventHandlers(callbacks: any): void {
    // Simulate Zoom-specific events
    setTimeout(() => {
      if (callbacks.onParticipantJoined) {
        callbacks.onParticipantJoined({
          id: 'zoom_user_456',
          name: 'Jane Smith',
          email: 'jane@example.com',
          joinedAt: new Date(),
          role: 'participant'
        });
      }
    }, 3000);

    setTimeout(() => {
      if (callbacks.onTranscriptionReceived) {
        callbacks.onTranscriptionReceived({
          speakerId: 'zoom_user_456',
          speakerName: 'Jane Smith',
          content: 'Thanks for joining. Let me share my screen to show the quarterly results.',
          startTime: 15.2,
          endTime: 20.8,
          confidence: 0.92
        });
      }
    }, 8000);
  }
}
