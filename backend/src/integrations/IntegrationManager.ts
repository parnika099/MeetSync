import { MeetingIntegration, MeetingCredentials } from './base/MeetingIntegration';
import { GoogleMeetIntegration } from './google-meet/GoogleMeetIntegration';
import { ZoomIntegration } from './zoom/ZoomIntegration';
import { TeamsIntegration } from './microsoft-teams/TeamsIntegration';
import { logger } from '../utils/logger';

export enum PlatformType {
  GOOGLE_MEET = 'GOOGLE_MEET',
  ZOOM = 'ZOOM',
  MICROSOFT_TEAMS = 'MICROSOFT_TEAMS'
}

export class IntegrationManager {
  private static instance: IntegrationManager;
  private integrations: Map<PlatformType, MeetingIntegration> = new Map();
  
  private constructor() {
    this.initializeIntegrations();
  }

  public static getInstance(): IntegrationManager {
    if (!IntegrationManager.instance) {
      IntegrationManager.instance = new IntegrationManager();
    }
    return IntegrationManager.instance;
  }

  private initializeIntegrations(): void {
    // Initialize integrations with credentials from environment
    const googleCredentials: MeetingCredentials = {
      clientId: process.env.GOOGLE_CLIENT_ID || '',
      clientSecret: process.env.GOOGLE_CLIENT_SECRET || '',
      redirectUri: process.env.GOOGLE_REDIRECT_URI || '',
      apiKey: process.env.GOOGLE_API_KEY || ''
    };

    const zoomCredentials: MeetingCredentials = {
      apiKey: process.env.ZOOM_API_KEY || '',
      apiSecret: process.env.ZOOM_API_SECRET || '',
      sdkKey: process.env.ZOOM_SDK_KEY || '',
      sdkSecret: process.env.ZOOM_SDK_SECRET || ''
    };

    const teamsCredentials: MeetingCredentials = {
      tenantId: process.env.TEAMS_TENANT_ID || '',
      clientId: process.env.TEAMS_CLIENT_ID || '',
      clientSecret: process.env.TEAMS_CLIENT_SECRET || '',
      applicationId: process.env.TEAMS_APP_ID || ''
    };

    this.integrations.set(PlatformType.GOOGLE_MEET, new GoogleMeetIntegration(googleCredentials));
    this.integrations.set(PlatformType.ZOOM, new ZoomIntegration(zoomCredentials));
    this.integrations.set(PlatformType.MICROSOFT_TEAMS, new TeamsIntegration(teamsCredentials));

    logger.info('Meeting integrations initialized successfully');
  }

  public getIntegration(platform: PlatformType): MeetingIntegration {
    const integration = this.integrations.get(platform);
    if (!integration) {
      throw new Error(`Integration not found for platform: ${platform}`);
    }
    return integration;
  }

  public detectPlatform(meetingUrl: string): PlatformType | null {
    for (const [platform, integration] of this.integrations.entries()) {
      if (integration.validateMeetingUrl(meetingUrl)) {
        return platform;
      }
    }
    return null;
  }

  public getAllIntegrations(): Map<PlatformType, MeetingIntegration> {
    return new Map(this.integrations);
  }

  public getSupportedPlatforms(): PlatformType[] {
    return Array.from(this.integrations.keys());
  }

  public getPlatformConfiguration(platform: PlatformType): Record<string, any> {
    const integration = this.getIntegration(platform);
    return integration.getConfiguration();
  }

  public getAllPlatformConfigurations(): Record<string, any> {
    const configurations: Record<string, any> = {};
    
    for (const [platform, integration] of this.integrations.entries()) {
      configurations[platform] = integration.getConfiguration();
    }
    
    return configurations;
  }

  /**
   * Test connection for a specific platform
   */
  public async testConnection(platform: PlatformType): Promise<boolean> {
    try {
      const integration = this.getIntegration(platform);
      // Implement connection test logic based on platform
      logger.info(`Testing connection for platform: ${platform}`);
      return true;
    } catch (error) {
      logger.error(`Connection test failed for platform ${platform}:`, error);
      return false;
    }
  }

  /**
   * Update credentials for a specific platform
   */
  public updateCredentials(platform: PlatformType, credentials: MeetingCredentials): void {
    try {
      let integration: MeetingIntegration;
      
      switch (platform) {
        case PlatformType.GOOGLE_MEET:
          integration = new GoogleMeetIntegration(credentials);
          break;
        case PlatformType.ZOOM:
          integration = new ZoomIntegration(credentials);
          break;
        case PlatformType.MICROSOFT_TEAMS:
          integration = new TeamsIntegration(credentials);
          break;
        default:
          throw new Error(`Unsupported platform: ${platform}`);
      }
      
      this.integrations.set(platform, integration);
      logger.info(`Credentials updated for platform: ${platform}`);
    } catch (error) {
      logger.error(`Failed to update credentials for platform ${platform}:`, error);
      throw error;
    }
  }
}
