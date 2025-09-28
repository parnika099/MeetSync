import axios from 'axios';
import { MeetingIntegration, MeetingCredentials, BotJoinOptions, BotStatus, MeetingInfo } from '../base/MeetingIntegration';
import { logger } from '../../utils/logger';

export class TeamsIntegration extends MeetingIntegration {
  private readonly API_BASE_URL = 'https://graph.microsoft.com/v1.0';
  private readonly TEAMS_URL_REGEX = /^https:\/\/teams\.microsoft\.com\/l\/meetup-join\/[\w%.-]+/i;

  constructor(credentials: MeetingCredentials) {
    super(credentials, 'MICROSOFT_TEAMS');
  }

  async joinMeeting(options: BotJoinOptions): Promise<{ botId: string; status: BotStatus }> {
    try {
      logger.info(`Joining Microsoft Teams meeting: ${options.meetingUrl}`);
      
      if (!this.validateMeetingUrl(options.meetingUrl)) {
        throw new Error('Invalid Microsoft Teams meeting URL format');
      }

      const response = await this.sendBotJoinRequest(options);
      
      return {
        botId: response.bot_id,
        status: {
          isJoined: true,
          joinedAt: new Date(),
          status: 'connected'
        }
      };
    } catch (error) {
      logger.error('Failed to join Microsoft Teams meeting:', error);
      throw error;
    }
  }

  async leaveMeeting(botId: string): Promise<void> {
    try {
      logger.info(`Leaving Microsoft Teams meeting with bot ID: ${botId}`);
      
      await this.sendBotLeaveRequest(botId);
      
      logger.info('Successfully left Microsoft Teams meeting');
    } catch (error) {
      logger.error('Failed to leave Microsoft Teams meeting:', error);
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
      logger.error('Failed to get Teams bot status:', error);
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
      // In a real implementation, you would use Microsoft Graph API
      const response = await this.fetchMeetingDetails(meetingId);
      
      return {
        id: meetingId,
        title: response.subject || 'Microsoft Teams Meeting',
        scheduledAt: new Date(response.start?.dateTime),
        duration: this.calculateDuration(response.start?.dateTime, response.end?.dateTime),
        participants: response.attendees || [],
        meetingUrl,
        platform: this.platform
      };
    } catch (error) {
      logger.error('Failed to fetch Teams meeting info:', error);
      return {
        id: meetingId,
        title: 'Microsoft Teams Meeting',
        scheduledAt: new Date(),
        participants: [],
        meetingUrl,
        platform: this.platform
      };
    }
  }

  validateMeetingUrl(url: string): boolean {
    return this.TEAMS_URL_REGEX.test(url);
  }

  extractMeetingId(url: string): string | null {
    // Extract meeting ID from Teams URL (simplified)
    const urlParams = new URLSearchParams(url.split('?')[1] || '');
    const threadId = urlParams.get('threadId');
    const messageId = urlParams.get('messageId');
    
    if (threadId && messageId) {
      return `${threadId}_${messageId}`;
    }
    
    // Fallback: generate ID from URL hash
    return btoa(url).substring(0, 20);
  }

  getConfiguration(): Record<string, any> {
    return {
      platform: 'MICROSOFT_TEAMS',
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
        'chat',
        'whiteboard',
        'file-sharing'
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
    logger.info(`Setting up event handlers for Teams bot: ${botId}`);
    
    // Setup Microsoft Graph webhooks for real-time events
    this.setupGraphWebhooks(botId, callbacks);
    
    // Mock implementation for demo
    this.simulateEventHandlers(callbacks);
  }

  private async sendBotJoinRequest(options: BotJoinOptions): Promise<any> {
    // API call to meeting bot service for Teams
    return {
      bot_id: `teams_bot_${Date.now()}`,
      status: 'connecting',
      meeting_url: options.meetingUrl
    };
  }

  private async sendBotLeaveRequest(botId: string): Promise<void> {
    logger.info(`Sending leave request for Teams bot: ${botId}`);
  }

  private async getBotStatusFromService(botId: string): Promise<any> {
    return {
      is_connected: true,
      joined_at: new Date().toISOString(),
      status: 'connected'
    };
  }

  private async fetchMeetingDetails(meetingId: string): Promise<any> {
    // Mock Microsoft Graph API response
    return {
      subject: 'Sprint Planning Meeting',
      start: { dateTime: new Date().toISOString() },
      end: { dateTime: new Date(Date.now() + 60 * 60 * 1000).toISOString() },
      attendees: []
    };
  }

  private calculateDuration(startTime: string, endTime: string): number {
    if (!startTime || !endTime) return 60; // default 60 minutes
    
    const start = new Date(startTime);
    const end = new Date(endTime);
    return Math.round((end.getTime() - start.getTime()) / (1000 * 60));
  }

  private setupGraphWebhooks(botId: string, callbacks: any): void {
    // Setup Microsoft Graph webhooks for real-time events
    logger.info(`Setting up Microsoft Graph webhooks for bot: ${botId}`);
  }

  private simulateEventHandlers(callbacks: any): void {
    // Simulate Teams-specific events
    setTimeout(() => {
      if (callbacks.onParticipantJoined) {
        callbacks.onParticipantJoined({
          id: 'teams_user_789',
          name: 'Mike Johnson',
          email: 'mike@company.com',
          joinedAt: new Date(),
          role: 'presenter'
        });
      }
    }, 4000);

    setTimeout(() => {
      if (callbacks.onTranscriptionReceived) {
        callbacks.onTranscriptionReceived({
          speakerId: 'teams_user_789',
          speakerName: 'Mike Johnson',
          content: 'Good morning everyone. Before we start, I want to remind everyone about our upcoming deadline next Friday.',
          startTime: 25.5,
          endTime: 33.2,
          confidence: 0.88
        });
      }
    }, 12000);
  }
}
