export interface MeetingCredentials {
  [key: string]: string;
}

export interface MeetingInfo {
  id: string;
  title: string;
  scheduledAt: Date;
  duration?: number;
  participants: string[];
  meetingUrl: string;
  platform: string;
}

export interface BotJoinOptions {
  meetingUrl: string;
  recordAudio?: boolean;
  recordVideo?: boolean;
  recordScreen?: boolean;
  outputFormats?: string[];
}

export interface BotStatus {
  isJoined: boolean;
  joinedAt?: Date;
  status: 'connecting' | 'connected' | 'disconnected' | 'error';
  error?: string;
}

export abstract class MeetingIntegration {
  protected credentials: MeetingCredentials;
  protected platform: string;

  constructor(credentials: MeetingCredentials, platform: string) {
    this.credentials = credentials;
    this.platform = platform;
  }

  /**
   * Join a meeting with the bot
   */
  abstract joinMeeting(options: BotJoinOptions): Promise<{ botId: string; status: BotStatus }>;

  /**
   * Leave a meeting
   */
  abstract leaveMeeting(botId: string): Promise<void>;

  /**
   * Get bot status in a meeting
   */
  abstract getBotStatus(botId: string): Promise<BotStatus>;

  /**
   * Get meeting information
   */
  abstract getMeetingInfo(meetingUrl: string): Promise<MeetingInfo>;

  /**
   * Validate meeting URL format
   */
  abstract validateMeetingUrl(url: string): boolean;

  /**
   * Extract meeting ID from URL
   */
  abstract extractMeetingId(url: string): string | null;

  /**
   * Get platform-specific configuration
   */
  abstract getConfiguration(): Record<string, any>;

  /**
   * Handle real-time events (transcription, participant changes, etc.)
   */
  abstract setupEventHandlers(botId: string, callbacks: {
    onTranscriptionReceived?: (transcription: any) => void;
    onParticipantJoined?: (participant: any) => void;
    onParticipantLeft?: (participant: any) => void;
    onMeetingEnded?: () => void;
    onError?: (error: any) => void;
  }): void;
}
