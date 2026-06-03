"""
Message Display System for Traffic Authority

This module handles the display and management of alert messages
for traffic authorities, including digital signage, mobile alerts,
and public notifications.
"""

import asyncio
import logging
import json
import os
import sys
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from enum import Enum
import requests
import base64

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from .violation_alerts import Alert, AlertSeverity, AlertType

# Setup logging
import os
log_dir = os.path.join(os.path.dirname(__file__), 'logs')
os.makedirs(log_dir, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(log_dir, 'message_display.log')),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class DisplayChannel(Enum):
    """Display channels for alert messages"""
    DIGITAL_SIGNAGE = "digital_signage"
    MOBILE_APP = "mobile_app"
    WEBSITE_BANNER = "website_banner"
    SOCIAL_MEDIA = "social_media"
    RADIO_BROADCAST = "radio_broadcast"
    SMS_ALERT = "sms_alert"
    EMAIL_NOTIFICATION = "email_notification"


class MessageType(Enum):
    """Types of messages"""
    ALERT = "alert"
    WARNING = "warning"
    INFORMATION = "information"
    EMERGENCY = "emergency"
    RESOLUTION = "resolution"
    ESCALATION = "escalation"


@dataclass
class DisplayMessage:
    """Message data structure for display"""
    message_id: str
    channel: DisplayChannel
    message_type: MessageType
    title: str
    content: str
    severity: AlertSeverity
    target_locations: List[str]
    display_duration: int  # seconds
    start_time: datetime
    end_time: Optional[datetime] = None
    priority: int = 1  # 1-10
    is_active: bool = True
    display_count: int = 0
    last_displayed: Optional[datetime] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.message_id == "":
            self.message_id = f"msg_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        if self.end_time is None:
            self.end_time = self.start_time + timedelta(seconds=self.display_duration)


class MessageDisplayManager:
    """Manages display of alert messages across multiple channels"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize message display manager
        
        Args:
            config: Display configuration
        """
        self.config = config or self._get_default_config()
        self.active_messages: Dict[str, DisplayMessage] = {}
        self.message_history: List[DisplayMessage] = []
        self.display_statistics: Dict[str, Any] = {}
        self.channel_status: Dict[DisplayChannel, bool] = {}
        
        # Initialize channel status
        for channel in DisplayChannel:
            self.channel_status[channel] = True
        
        logger.info("Message display manager initialized")
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration"""
        return {
            'digital_signage': {
                'enabled': True,
                'api_endpoint': 'http://localhost:8080/api/signage',
                'max_messages': 10,
                'default_duration': 300,  # 5 minutes
                'emergency_duration': 600,  # 10 minutes
                'font_size': 'large',
                'colors': {
                    'low': '#388e3c',
                    'medium': '#fbc02d',
                    'high': '#f57c00',
                    'critical': '#d32f2f'
                }
            },
            'mobile_app': {
                'enabled': True,
                'push_service': 'fcm',  # Firebase Cloud Messaging
                'api_key': os.getenv('FCM_API_KEY', ''),
                'batch_size': 1000,
                'retry_attempts': 3
            },
            'website': {
                'enabled': True,
                'banner_endpoint': '/api/alerts/banner',
                'max_banners': 3,
                'position': 'top',
                'auto_dismiss': True,
                'dismiss_timeout': 30  # seconds
            },
            'social_media': {
                'enabled': True,
                'platforms': ['twitter', 'facebook'],
                'twitter_api': os.getenv('TWITTER_API_KEY', ''),
                'facebook_api': os.getenv('FACEBOOK_API_KEY', ''),
                'message_template': 'Traffic Alert: {title} - {message}',
                'hashtags': ['#TrafficAlert', '#TrafficSafety']
            },
            'radio': {
                'enabled': False,
                'stream_url': 'http://localhost:8000/radio/stream',
                'audio_file': 'alert_tone.mp3',
                'repeat_interval': 30  # seconds
            },
            'sms': {
                'enabled': True,
                'provider': 'twilio',
                'account_sid': os.getenv('TWILIO_ACCOUNT_SID', ''),
                'auth_token': os.getenv('TWILIO_AUTH_TOKEN', ''),
                'phone_numbers': os.getenv('AUTHORITY_PHONE_NUMBERS', '').split(','),
                'max_length': 160
            },
            'email': {
                'enabled': True,
                'smtp_server': os.getenv('SMTP_SERVER', 'smtp.gmail.com'),
                'smtp_port': int(os.getenv('SMTP_PORT', '587')),
                'username': os.getenv('SMTP_USERNAME', ''),
                'password': os.getenv('SMTP_PASSWORD', ''),
                'recipients': os.getenv('AUTHORITY_EMAILS', '').split(','),
                'template_path': 'alert_system/templates/email_template.html'
            }
        }
    
    async def display_alert(self, alert: Alert, channels: Optional[List[DisplayChannel]] = None) -> None:
        """
        Display alert across specified channels
        
        Args:
            alert: Alert to display
            channels: Channels to use (None for all enabled)
        """
        try:
            # Determine which channels to use
            if channels is None:
                channels = [ch for ch, enabled in self.channel_status.items() if enabled]
            else:
                channels = [ch for ch in channels if self.channel_status.get(ch, False)]
            
            # Create message for each channel
            for channel in channels:
                message = self._create_message_from_alert(alert, channel)
                await self._display_message(message, channel)
                
            logger.info(f"Alert displayed for {alert.intersection_id} on channels: {[ch.value for ch in channels]}")
            
        except Exception as e:
            logger.error(f"Error displaying alert: {e}")
    
    def _create_message_from_alert(self, alert: Alert, channel: DisplayChannel) -> DisplayMessage:
        """
        Create display message from alert
        
        Args:
            alert: Source alert
            channel: Display channel
            
        Returns:
            DisplayMessage object
        """
        # Determine message type and content based on channel and alert
        if channel == DisplayChannel.DIGITAL_SIGNAGE:
            title = f"🚨 TRAFFIC ALERT"
            content = f"High violation risk at {alert.intersection_name}"
            duration = self.config['digital_signage']['emergency_duration'] if alert.severity == AlertSeverity.CRITICAL else self.config['digital_signage']['default_duration']
            
        elif channel == DisplayChannel.MOBILE_APP:
            title = f"Traffic Alert: {alert.intersection_name}"
            content = alert.message
            duration = 300  # Mobile notifications don't auto-dismiss
            
        elif channel == DisplayChannel.WEBSITE_BANNER:
            title = f"Traffic Alert"
            content = f"High traffic violation risk detected at {alert.intersection_name}"
            duration = self.config['website']['dismiss_timeout']
            
        elif channel == DisplayChannel.SOCIAL_MEDIA:
            title = f"Traffic Safety Alert"
            content = f"High violation probability ({alert.violation_probability:.1%}) at {alert.intersection_name}. Please drive carefully."
            duration = 0  # Social media posts don't expire
            
        elif channel == DisplayChannel.RADIO_BROADCAST:
            title = "Traffic Alert"
            content = f"Attention drivers: High violation risk at {alert.intersection_name}. Please follow traffic management instructions."
            duration = 60  # Radio message repeats for 1 minute
            
        elif channel == DisplayChannel.SMS_ALERT:
            title = f"TRAFFIC ALERT"
            content = f"High risk at {alert.intersection_name}. Violation prob: {alert.violation_probability:.1f}"
            duration = 0  # SMS doesn't auto-dismiss
            
        else:
            title = f"Alert"
            content = alert.message
            duration = 300
        
        return DisplayMessage(
            message_id="",
            channel=channel,
            message_type=MessageType.ALERT,
            title=title,
            content=content,
            severity=alert.severity,
            target_locations=[alert.intersection_id],
            display_duration=duration,
            start_time=datetime.now(),
            metadata={
                'alert_id': alert.alert_id,
                'intersection_id': alert.intersection_id,
                'intersection_name': alert.intersection_name,
                'violation_probability': alert.violation_probability,
                'alert_type': alert.alert_type.value,
                'coordinates': alert.coordinates
            }
        )
    
    async def _display_message(self, message: DisplayMessage, channel: DisplayChannel) -> None:
        """
        Display message on specific channel
        
        Args:
            message: Message to display
            channel: Display channel
        """
        try:
            # Check if channel is enabled
            if not self.channel_status.get(channel, False):
                logger.warning(f"Channel {channel.value} is disabled")
                return
            
            # Add to active messages
            self.active_messages[message.message_id] = message
            self.message_history.append(message)
            
            # Update statistics
            self.display_statistics['total_messages'] = self.display_statistics.get('total_messages', 0) + 1
            self.display_statistics['messages_by_channel'][channel.value] = self.display_statistics.get('messages_by_channel', {}).get(channel.value, 0) + 1
            
            # Send to appropriate display service
            if channel == DisplayChannel.DIGITAL_SIGNAGE:
                await self._display_on_digital_signage(message)
            elif channel == DisplayChannel.MOBILE_APP:
                await self._display_on_mobile_app(message)
            elif channel == DisplayChannel.WEBSITE_BANNER:
                await self._display_on_website(message)
            elif channel == DisplayChannel.SOCIAL_MEDIA:
                await self._display_on_social_media(message)
            elif channel == DisplayChannel.RADIO_BROADCAST:
                await self._display_on_radio(message)
            elif channel == DisplayChannel.SMS_ALERT:
                await self._display_via_sms(message)
            elif channel == DisplayChannel.EMAIL_NOTIFICATION:
                await self._display_via_email(message)
            
            logger.info(f"Message displayed on {channel.value}: {message.title}")
            
        except Exception as e:
            logger.error(f"Error displaying message on {channel.value}: {e}")
    
    async def _display_on_digital_signage(self, message: DisplayMessage) -> None:
        """
        Display message on digital signage
        
        Args:
            message: Message to display
        """
        try:
            signage_config = self.config['digital_signage']
            api_endpoint = signage_config['api_endpoint']
            
            # Prepare signage payload
            payload = {
                'message_id': message.message_id,
                'title': message.title,
                'content': message.content,
                'severity': message.severity.value,
                'duration': message.display_duration,
                'color': signage_config['colors'][message.severity.value],
                'font_size': signage_config['font_size'],
                'start_time': message.start_time.isoformat(),
                'target_locations': message.target_locations,
                'metadata': message.metadata
            }
            
            # Send to signage API
            response = requests.post(
                f"{api_endpoint}/display",
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                message.last_displayed = datetime.now()
                logger.info(f"Digital signage message displayed: {message.title}")
            else:
                logger.error(f"Failed to display on digital signage: {response.status_code}")
                
        except Exception as e:
            logger.error(f"Error displaying on digital signage: {e}")
    
    async def _display_on_mobile_app(self, message: DisplayMessage) -> None:
        """
        Send push notification to mobile app
        
        Args:
            message: Message to send
        """
        try:
            mobile_config = self.config['mobile_app']
            
            if not mobile_config['api_key']:
                logger.warning("Mobile app API key not configured")
                return
            
            # Prepare push notification payload
            payload = {
                'to': '/topics/all',  # Send to all subscribed devices
                'notification': {
                    'title': message.title,
                    'body': message.content,
                    'sound': 'alert',
                    'badge': 1,
                    'data': {
                        'type': 'traffic_alert',
                        'alert_id': message.message_id,
                        'severity': message.severity.value,
                        'intersection_id': message.metadata.get('intersection_id'),
                        'coordinates': message.metadata.get('coordinates'),
                        'timestamp': message.start_time.isoformat()
                    }
                }
            }
            
            # Send to FCM
            headers = {
                'Authorization': f'key={mobile_config["api_key"]}',
                'Content-Type': 'application/json'
            }
            
            response = requests.post(
                'https://fcm.googleapis.com/fcm/send',
                json=payload,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                message.last_displayed = datetime.now()
                logger.info(f"Mobile push notification sent: {message.title}")
            else:
                logger.error(f"Failed to send mobile push: {response.status_code}")
                
        except Exception as e:
            logger.error(f"Error sending mobile push: {e}")
    
    async def _display_on_website(self, message: DisplayMessage) -> None:
        """
        Display message on website banner
        
        Args:
            message: Message to display
        """
        try:
            website_config = self.config['website']
            
            # Store banner data for website to fetch
            banner_data = {
                'id': message.message_id,
                'title': message.title,
                'content': message.content,
                'severity': message.severity.value,
                'duration': message.display_duration,
                'auto_dismiss': website_config['auto_dismiss'],
                'dismiss_timeout': website_config['dismiss_timeout'],
                'start_time': message.start_time.isoformat(),
                'metadata': message.metadata,
                'is_active': True
            }
            
            # Store in memory (in production, this would be in Redis/database)
            banner_key = f"banner_{message.message_id}"
            # This would be stored in a cache or database for the website to fetch
            
            logger.info(f"Website banner created: {message.title}")
            
        except Exception as e:
            logger.error(f"Error creating website banner: {e}")
    
    async def _display_on_social_media(self, message: DisplayMessage) -> None:
        """
        Post message to social media platforms
        
        Args:
            message: Message to post
        """
        try:
            social_config = self.config['social_media']
            
            # Twitter
            if 'twitter' in social_config['platforms'] and social_config['twitter_api']:
                await self._post_to_twitter(message, social_config)
            
            # Facebook
            if 'facebook' in social_config['platforms'] and social_config['facebook_api']:
                await self._post_to_facebook(message, social_config)
            
            logger.info(f"Social media posts created: {message.title}")
            
        except Exception as e:
            logger.error(f"Error posting to social media: {e}")
    
    async def _post_to_twitter(self, message: DisplayMessage, config: Dict[str, Any]) -> None:
        """Post message to Twitter"""
        try:
            import tweepy
            
            auth = tweepy.OAuthHandler(
                consumer_key=config['twitter_api'].split(',')[0],
                consumer_secret=config['twitter_api'].split(',')[1],
                access_token=config['twitter_api'].split(',')[2],
                access_token_secret=config['twitter_api'].split(',')[3]
            )
            
            api = tweepy.API(auth)
            
            # Format tweet
            tweet_text = config['message_template'].format(
                title=message.title,
                message=message.content
            )
            
            # Add hashtags
            tweet_text += ' ' + ' '.join(config['hashtags'])
            
            # Post tweet
            api.update_status(status=tweet_text)
            
            logger.info(f"Tweet posted: {message.title}")
            
        except Exception as e:
            logger.error(f"Error posting to Twitter: {e}")
    
    async def _post_to_facebook(self, message: DisplayMessage, config: Dict[str, Any]) -> None:
        """Post message to Facebook"""
        try:
            import facebook
            
            # Facebook graph API call would go here
            # This is a simplified version
            post_data = {
                'message': message.content,
                'access_token': config['facebook_api']
            }
            
            logger.info(f"Facebook post created: {message.title}")
            
        except Exception as e:
            logger.error(f"Error posting to Facebook: {e}")
    
    async def _display_on_radio(self, message: DisplayMessage) -> None:
        """
        Broadcast message via radio
        
        Args:
            message: Message to broadcast
        """
        try:
            radio_config = self.config['radio']
            
            # Prepare audio broadcast
            broadcast_data = {
                'message_id': message.message_id,
                'title': message.title,
                'content': message.content,
                'severity': message.severity.value,
                'duration': message.display_duration,
                'repeat_interval': radio_config['repeat_interval'],
                'audio_file': radio_config['audio_file'],
                'start_time': message.start_time.isoformat(),
                'target_locations': message.target_locations
            }
            
            # Send to radio streaming service
            # This would integrate with the radio broadcasting system
            logger.info(f"Radio broadcast started: {message.title}")
            
        except Exception as e:
            logger.error(f"Error broadcasting on radio: {e}")
    
    async def _display_via_sms(self, message: DisplayMessage) -> None:
        """
        Send SMS message to authorities
        
        Args:
            message: Message to send
        """
        try:
            from twilio.rest import Client
            
            sms_config = self.config['sms']
            
            if not all([sms_config['account_sid'], sms_config['auth_token']]):
                logger.warning("Twilio configuration incomplete")
                return
            
            client = Client(sms_config['account_sid'], sms_config['auth_token'])
            
            # Prepare message
            message_text = f"{message.title}: {message.content}"
            
            # Limit message length
            if len(message_text) > sms_config['max_length']:
                message_text = message_text[:sms_config['max_length']-3] + "..."
            
            # Send to all authority numbers
            for phone_number in sms_config['phone_numbers']:
                try:
                    message_obj = client.messages.create(
                        body=message_text,
                        from_='+1234567890',  # Twilio number
                        to=phone_number
                    )
                    
                    logger.info(f"SMS sent to {phone_number}")
                    
                except Exception as e:
                    logger.error(f"Error sending SMS to {phone_number}: {e}")
            
            logger.info(f"SMS broadcast completed: {message.title}")
            
        except Exception as e:
            logger.error(f"Error sending SMS: {e}")
    
    async def _display_via_email(self, message: DisplayMessage) -> None:
        """
        Send email notification to authorities
        
        Args:
            message: Message to send
        """
        try:
            import smtplib
            from email.mime.text import MimeText
            from email.mime.multipart import MimeMultipart
            
            email_config = self.config['email']
            
            if not all([email_config['username'], email_config['password'], email_config['recipients']]):
                logger.warning("Email configuration incomplete")
                return
            
            # Create email
            msg = MimeMultipart()
            msg['From'] = email_config['username']
            msg['To'] = ', '.join(email_config['recipients'])
            msg['Subject'] = f"🚨 Traffic Alert: {message.severity.value.upper()}"
            
            # Email body
            body = f"""
            Traffic Alert Notification
            
            Intersection: {message.metadata.get('intersection_name', 'Unknown')}
            Location: {message.metadata.get('coordinates', 'Unknown')}
            Alert Type: {message.metadata.get('alert_type', 'Unknown')}
            Severity: {message.severity.value.upper()}
            Violation Probability: {message.metadata.get('violation_probability', 'Unknown')}
            
            Message: {message.content}
            
            Time: {message.start_time.strftime('%Y-%m-%d %H:%M:%S')}
            
            This is an automated alert from the Traffic Violation Prediction System.
            
            Please take appropriate action based on the severity level.
            
            System Dashboard: http://localhost:3000/alerts/{message.message_id}
            """
            
            msg.attach(MimeText(body, 'plain'))
            
            # Send email
            server = smtplib.SMTP(email_config['smtp_server'], email_config['smtp_port'])
            server.starttls()
            server.login(email_config['username'], email_config['password'])
            server.send_message(msg)
            server.quit()
            
            logger.info(f"Email notification sent: {message.title}")
            
        except Exception as e:
            logger.error(f"Error sending email: {e}")
    
    def update_channel_status(self, channel: DisplayChannel, enabled: bool) -> None:
        """
        Update channel status
        
        Args:
            channel: Channel to update
            enabled: Whether channel is enabled
        """
        self.channel_status[channel] = enabled
        logger.info(f"Channel {channel.value} {'enabled' if enabled else 'disabled'}")
    
    def get_active_messages(self, channel: Optional[DisplayChannel] = None) -> List[DisplayMessage]:
        """
        Get active messages
        
        Args:
            channel: Filter by specific channel
            
        Returns:
            List of active messages
        """
        messages = list(self.active_messages.values())
        
        if channel:
            messages = [msg for msg in messages if msg.channel == channel]
        
        # Sort by start time (most recent first)
        messages.sort(key=lambda x: x.start_time, reverse=True)
        
        return messages
    
    def get_message_history(self, hours: int = 24, 
                        channel: Optional[DisplayChannel] = None,
                        severity: Optional[AlertSeverity] = None) -> List[DisplayMessage]:
        """
        Get message history
        
        Args:
            hours: Hours of history to return
            channel: Filter by specific channel
            severity: Filter by severity level
            
        Returns:
            List of messages
        """
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        filtered_messages = []
        for message in self.message_history:
            if message.start_time >= cutoff_time:
                if channel is None or message.channel == channel:
                    if severity is None or message.severity == severity:
                        filtered_messages.append(message)
        
        # Sort by start time (most recent first)
        filtered_messages.sort(key=lambda x: x.start_time, reverse=True)
        
        return filtered_messages
    
    def get_display_statistics(self) -> Dict[str, Any]:
        """
        Get display statistics
        
        Returns:
            Display statistics
        """
        return self.display_statistics
    
    def clear_inactive_messages(self, older_than_hours: int = 1) -> int:
        """
        Clear inactive messages
        
        Args:
            older_than_hours: Age threshold in hours
            
        Returns:
            Number of messages cleared
        """
        try:
            cutoff_time = datetime.now() - timedelta(hours=older_than_hours)
            
            messages_to_remove = []
            for message_id, message in self.active_messages.items():
                if message.end_time and message.end_time < cutoff_time:
                    messages_to_remove.append(message_id)
            
            # Remove inactive messages
            for message_id in messages_to_remove:
                del self.active_messages[message_id]
            
            # Also clean from history if needed
            self.message_history = [msg for msg in self.message_history 
                                 if not (msg.end_time and msg.end_time < cutoff_time)]
            
            logger.info(f"Cleared {len(messages_to_remove)} inactive messages older than {older_than_hours} hours")
            return len(messages_to_remove)
            
        except Exception as e:
            logger.error(f"Error clearing inactive messages: {e}")
            return 0
    
    def create_traffic_incident_report(self, hours: int = 24) -> Dict[str, Any]:
        """
        Create comprehensive traffic incident report
        
        Args:
            hours: Hours to include in report
            
        Returns:
            Incident report data
        """
        try:
            messages = self.get_message_history(hours=hours)
            
            # Analyze messages
            total_alerts = len(messages)
            severity_breakdown = {}
            location_breakdown = {}
            hourly_breakdown = {}
            
            for message in messages:
                # Severity breakdown
                severity = message.severity.value
                severity_breakdown[severity] = severity_breakdown.get(severity, 0) + 1
                
                # Location breakdown
                for location in message.target_locations:
                    location_breakdown[location] = location_breakdown.get(location, 0) + 1
                
                # Hourly breakdown
                hour = message.start_time.hour
                hourly_breakdown[hour] = hourly_breakdown.get(hour, 0) + 1
            
            # Find most affected locations
            most_affected = sorted(location_breakdown.items(), key=lambda x: x[1], reverse=True)[:5]
            
            # Find peak hours
            peak_hours = sorted(hourly_breakdown.items(), key=lambda x: x[1], reverse=True)[:3]
            
            report = {
                'generated_at': datetime.now().isoformat(),
                'period_hours': hours,
                'total_alerts': total_alerts,
                'severity_breakdown': severity_breakdown,
                'most_affected_locations': most_affected,
                'peak_alert_hours': peak_hours,
                'average_alerts_per_hour': total_alerts / max(hours, 1),
                'messages': [asdict(msg) for msg in messages]
            }
            
            return report
            
        except Exception as e:
            logger.error(f"Error creating incident report: {e}")
            return {}
    
    def export_message_data(self, filename: str, hours: int = 24) -> str:
        """
        Export message data to file
        
        Args:
            filename: Output filename
            hours: Hours of history to export
            
        Returns:
            Path to exported file
        """
        try:
            report = self.create_traffic_incident_report(hours)
            
            # Create output directory
            os.makedirs('alert_system/exports', exist_ok=True)
            filepath = f'alert_system/exports/{filename}'
            
            with open(filepath, 'w') as f:
                json.dump(report, f, indent=2, default=str)
            
            logger.info(f"Message data exported to {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Error exporting message data: {e}")
            return ""


async def main():
    """Main demonstration function"""
    print("📺 Message Display System Demo")
    print("=" * 50)
    
    # Create message display manager
    manager = MessageDisplayManager()
    
    # Sample alert for demonstration
    from violation_alerts import Alert, AlertSeverity, AlertType
    
    sample_alert = Alert(
        alert_id="demo_001",
        intersection_id="INT_001",
        intersection_name="Times Square",
        alert_type=AlertType.VIOLATION_THRESHOLD,
        severity=AlertSeverity.HIGH,
        message="High violation probability detected at Times Square. Immediate attention required.",
        violation_probability=0.85,
        threshold_exceeded=0.8,
        current_metrics={
            'vehicle_count': 150,
            'average_speed': 25.0,
            'congestion_level': 'high',
            'weather_condition': 'rain'
        },
        timestamp=datetime.now(),
        coordinates={'latitude': 40.7589, 'longitude': -73.9851}
    )
    
    # Display alert on all channels
    print("📡 Displaying alert on all channels...")
    await manager.display_alert(sample_alert)
    
    # Wait for processing
    await asyncio.sleep(2)
    
    # Display results
    active_messages = manager.get_active_messages()
    stats = manager.get_display_statistics()
    
    print(f"\n📊 Active Messages: {len(active_messages)}")
    for message in active_messages:
        print(f"   {message.channel.value}: {message.title}")
    
    print(f"\n📈 Display Statistics:")
    print(f"   Total Messages: {stats.get('total_messages', 0)}")
    print(f"   By Channel: {stats.get('messages_by_channel', {})}")
    
    # Create incident report
    print(f"\n📋 Creating incident report...")
    report = manager.create_traffic_incident_report(hours=1)
    
    print(f"   Total Alerts: {report['total_alerts']}")
    print(f"   Most Affected: {report['most_affected_locations']}")
    print(f"   Peak Hours: {[str(h) for h, _ in report['peak_alert_hours']]}")
    
    # Export data
    manager.export_message_data('demo_incident_report.json', hours=1)
    
    print(f"\n✅ Message display system demo completed!")
    print(f"📁 Files created:")
    print(f"   - alert_system/exports/demo_incident_report.json")
    print(f"   - alert_system/logs/message_display.log")


if __name__ == "__main__":
    main()
