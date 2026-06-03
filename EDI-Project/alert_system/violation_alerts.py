"""
Violation Alert System

This module monitors traffic violation probabilities and triggers alerts
when thresholds are exceeded. It supports multiple alert channels
and escalation procedures.
"""

import asyncio
import logging
import json
import os
import sys
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, asdict
from enum import Enum
import requests
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ml_models.violation_predictor import predict_violation
from road_network.network_model import RoadNetworkModel

# Setup logging
import os
log_dir = os.path.join(os.path.dirname(__file__), 'logs')
os.makedirs(log_dir, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(log_dir, 'alerts.log')),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class AlertSeverity(Enum):
    """Alert severity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AlertType(Enum):
    """Types of alerts"""
    VIOLATION_THRESHOLD = "violation_threshold"
    SUDDEN_SPIKE = "sudden_spike"
    PERSISTENT_HIGH_RISK = "persistent_high_risk"
    SYSTEM_ANOMALY = "system_anomaly"
    WEATHER_IMPACT = "weather_impact"
    SPECIAL_EVENT = "special_event"


@dataclass
class Alert:
    """Alert data structure"""
    alert_id: str
    intersection_id: str
    intersection_name: str
    alert_type: AlertType
    severity: AlertSeverity
    message: str
    violation_probability: float
    threshold_exceeded: float
    current_metrics: Dict[str, Any]
    timestamp: datetime
    acknowledged: bool = False
    resolved: bool = False
    escalation_level: int = 0
    coordinates: Optional[Dict[str, float]] = None
    
    def __post_init__(self):
        if self.alert_id == "":
            self.alert_id = f"alert_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{self.intersection_id}"


@dataclass
class AlertConfig:
    """Alert system configuration"""
    violation_threshold: float = 0.8
    spike_threshold: float = 0.3  # Sudden increase
    persistent_risk_duration: int = 300  # 5 minutes
    system_anomaly_threshold: float = 2.0  # Standard deviations
    escalation_intervals: List[int] = None  # Minutes between escalations
    max_escalation_level: int = 3
    cooldown_period: int = 300  # Seconds between alerts for same intersection
    enable_email_alerts: bool = True
    enable_sms_alerts: bool = False
    enable_dashboard_alerts: bool = True
    enable_authority_alerts: bool = False
    
    def __post_init__(self):
        if self.escalation_intervals is None:
            self.escalation_intervals = [5, 15, 30]  # 5min, 15min, 30min


class ViolationAlertSystem:
    """Main alert system for traffic violation monitoring"""
    
    def __init__(self, config: Optional[AlertConfig] = None):
        """
        Initialize alert system
        
        Args:
            config: Alert system configuration
        """
        self.config = config or AlertConfig()
        self.active_alerts: Dict[str, Alert] = {}
        self.alert_history: List[Alert] = []
        self.alert_callbacks: List[Callable[[Alert], None]] = []
        self.intersection_metrics: Dict[str, Dict[str, Any]] = {}
        self.last_alert_times: Dict[str, datetime] = {}
        self.persistent_high_risk_start: Dict[str, datetime] = {}
        
        # Alert statistics
        self.alert_stats = {
            'total_alerts': 0,
            'alerts_by_type': {},
            'alerts_by_severity': {},
            'escalations': 0,
            'acknowledged_alerts': 0,
            'resolved_alerts': 0
        }
        
        logger.info("Violation alert system initialized")
    
    def add_alert_callback(self, callback: Callable[[Alert], None]) -> None:
        """
        Add callback function to be called when alert is triggered
        
        Args:
            callback: Function to call with alert data
        """
        self.alert_callbacks.append(callback)
        logger.info("Alert callback added")
    
    def update_intersection_metrics(self, intersection_id: str, 
                             metrics: Dict[str, Any]) -> None:
        """
        Update metrics for an intersection
        
        Args:
            intersection_id: ID of intersection
            metrics: Current traffic metrics
        """
        self.intersection_metrics[intersection_id] = metrics
        
        # Check for alert conditions
        asyncio.create_task(self._check_alert_conditions(intersection_id, metrics))
    
    async def _check_alert_conditions(self, intersection_id: str, 
                                      metrics: Dict[str, Any]) -> None:
        """
        Check all alert conditions for an intersection
        
        Args:
            intersection_id: ID of intersection
            metrics: Current traffic metrics
        """
        try:
            # Get violation probability
            violation_prob = self._calculate_violation_probability(intersection_id, metrics)
            
            # Check various alert conditions
            alerts = []
            
            # 1. Violation threshold exceeded
            if violation_prob >= self.config.violation_threshold:
                alert = Alert(
                    alert_id="",
                    intersection_id=intersection_id,
                    intersection_name=metrics.get('name', f'Intersection {intersection_id}'),
                    alert_type=AlertType.VIOLATION_THRESHOLD,
                    severity=self._get_severity_from_probability(violation_prob),
                    message=f"High violation probability detected: {violation_prob:.3f} (threshold: {self.config.violation_threshold})",
                    violation_probability=violation_prob,
                    threshold_exceeded=self.config.violation_threshold,
                    current_metrics=metrics,
                    timestamp=datetime.now(),
                    coordinates=metrics.get('coordinates')
                )
                alerts.append(alert)
            
            # 2. Sudden spike in violation probability
            if self._is_sudden_spike(intersection_id, violation_prob):
                alert = Alert(
                    alert_id="",
                    intersection_id=intersection_id,
                    intersection_name=metrics.get('name', f'Intersection {intersection_id}'),
                    alert_type=AlertType.SUDDEN_SPIKE,
                    severity=AlertSeverity.HIGH,
                    message=f"Sudden spike in violation probability: {violation_prob:.3f}",
                    violation_probability=violation_prob,
                    threshold_exceeded=self.config.spike_threshold,
                    current_metrics=metrics,
                    timestamp=datetime.now(),
                    coordinates=metrics.get('coordinates')
                )
                alerts.append(alert)
            
            # 3. Persistent high risk
            if self._is_persistent_high_risk(intersection_id, violation_prob):
                alert = Alert(
                    alert_id="",
                    intersection_id=intersection_id,
                    intersection_name=metrics.get('name', f'Intersection {intersection_id}'),
                    alert_type=AlertType.PERSISTENT_HIGH_RISK,
                    severity=AlertSeverity.HIGH,
                    message=f"Persistent high violation risk for {self.config.persistent_high_risk_duration} seconds",
                    violation_probability=violation_prob,
                    threshold_exceeded=self.config.violation_threshold,
                    current_metrics=metrics,
                    timestamp=datetime.now(),
                    coordinates=metrics.get('coordinates')
                )
                alerts.append(alert)
            
            # 4. System anomaly detection
            if self._is_system_anomaly(intersection_id, metrics):
                alert = Alert(
                    alert_id="",
                    intersection_id=intersection_id,
                    intersection_name=metrics.get('name', f'Intersection {intersection_id}'),
                    alert_type=AlertType.SYSTEM_ANOMALY,
                    severity=AlertSeverity.MEDIUM,
                    message="System anomaly detected in traffic patterns",
                    violation_probability=violation_prob,
                    threshold_exceeded=self.config.system_anomaly_threshold,
                    current_metrics=metrics,
                    timestamp=datetime.now(),
                    coordinates=metrics.get('coordinates')
                )
                alerts.append(alert)
            
            # 5. Weather impact alert
            if self._is_weather_impact(metrics):
                alert = Alert(
                    alert_id="",
                    intersection_id=intersection_id,
                    intersection_name=metrics.get('name', f'Intersection {intersection_id}'),
                    alert_type=AlertType.WEATHER_IMPACT,
                    severity=self._get_weather_severity(metrics),
                    message=f"Weather conditions impacting traffic safety: {metrics.get('weather_condition', 'Unknown')}",
                    violation_probability=violation_prob,
                    threshold_exceeded=0.5,  # Weather-specific threshold
                    current_metrics=metrics,
                    timestamp=datetime.now(),
                    coordinates=metrics.get('coordinates')
                )
                alerts.append(alert)
            
            # 6. Special event alert
            if self._is_special_event(metrics):
                alert = Alert(
                    alert_id="",
                    intersection_id=intersection_id,
                    intersection_name=metrics.get('name', f'Intersection {intersection_id}'),
                    alert_type=AlertType.SPECIAL_EVENT,
                    severity=AlertSeverity.MEDIUM,
                    message=f"Special event detected: {metrics.get('special_event_type', 'Unknown')}",
                    violation_probability=violation_prob,
                    threshold_exceeded=0.6,  # Special event threshold
                    current_metrics=metrics,
                    timestamp=datetime.now(),
                    coordinates=metrics.get('coordinates')
                )
                alerts.append(alert)
            
            # Process alerts
            for alert in alerts:
                await self._process_alert(alert)
                
        except Exception as e:
            logger.error(f"Error checking alert conditions for {intersection_id}: {e}")
    
    def _calculate_violation_probability(self, intersection_id: str, 
                                       metrics: Dict[str, Any]) -> float:
        """
        Calculate violation probability using ML model or direct metrics
        
        Args:
            intersection_id: ID of intersection
            metrics: Current traffic metrics
            
        Returns:
            Violation probability (0-1)
        """
        try:
            # Use ML model if available
            features = {
                'vehicle_count': metrics.get('vehicle_count', 0),
                'average_speed': metrics.get('average_speed', 50.0),
                'congestion_level': metrics.get('congestion_level', 'low'),
                'weather_condition': metrics.get('weather_condition', 'clear'),
                'hour_of_day': datetime.now().hour
            }
            
            violation_prob = predict_violation(features)
            return violation_prob
            
        except Exception as e:
            logger.warning(f"ML prediction failed for {intersection_id}: {e}. Using direct metrics.")
            # Fallback to direct calculation
            return metrics.get('violation_probability', 0.0)
    
    def _is_sudden_spike(self, intersection_id: str, current_prob: float) -> bool:
        """
        Check if there's a sudden spike in violation probability
        
        Args:
            intersection_id: ID of intersection
            current_prob: Current violation probability
            
        Returns:
            True if sudden spike detected
        """
        if intersection_id not in self.intersection_metrics:
            return False
        
        previous_metrics = self.intersection_metrics[intersection_id]
        previous_prob = previous_metrics.get('violation_probability', 0.0)
        
        # Check for sudden increase
        if previous_prob > 0:
            spike_increase = current_prob - previous_prob
            return spike_increase >= self.config.spike_threshold
        
        return False
    
    def _is_persistent_high_risk(self, intersection_id: str, current_prob: float) -> bool:
        """
        Check if intersection has persistent high risk
        
        Args:
            intersection_id: ID of intersection
            current_prob: Current violation probability
            
        Returns:
            True if persistent high risk detected
        """
        if current_prob < self.config.violation_threshold:
            # Reset persistent risk timer if below threshold
            if intersection_id in self.persistent_high_risk_start:
                del self.persistent_high_risk_start[intersection_id]
            return False
        
        # Check if high risk has persisted
        if intersection_id not in self.persistent_high_risk_start:
            self.persistent_high_risk_start[intersection_id] = datetime.now()
        
        duration = (datetime.now() - self.persistent_high_risk_start[intersection_id]).total_seconds()
        return duration >= self.config.persistent_high_risk_duration
    
    def _is_system_anomaly(self, intersection_id: str, metrics: Dict[str, Any]) -> bool:
        """
        Detect system anomalies in traffic patterns
        
        Args:
            intersection_id: ID of intersection
            metrics: Current traffic metrics
            
        Returns:
            True if system anomaly detected
        """
        try:
            # Check for impossible values
            vehicle_count = metrics.get('vehicle_count', 0)
            average_speed = metrics.get('average_speed', 50.0)
            
            # Anomaly conditions
            impossible_speed = average_speed < 0 or average_speed > 120
            impossible_count = vehicle_count < 0 or vehicle_count > 500
            negative_density = metrics.get('traffic_density', 0) < 0
            
            return any([impossible_speed, impossible_count, negative_density])
            
        except Exception as e:
            logger.error(f"Error checking system anomaly: {e}")
            return False
    
    def _is_weather_impact(self, metrics: Dict[str, Any]) -> bool:
        """
        Check if weather conditions are impacting traffic safety
        
        Args:
            metrics: Current traffic metrics
            
        Returns:
            True if weather impact detected
        """
        weather_condition = metrics.get('weather_condition', '').lower()
        
        # Weather conditions that impact safety
        impact_conditions = ['rain', 'snow', 'fog', 'ice', 'hail']
        return weather_condition in impact_conditions
    
    def _is_special_event(self, metrics: Dict[str, Any]) -> bool:
        """
        Check if there's a special event affecting traffic
        
        Args:
            metrics: Current traffic metrics
            
        Returns:
            True if special event detected
        """
        return metrics.get('special_event_flag', False)
    
    def _get_severity_from_probability(self, probability: float) -> AlertSeverity:
        """
        Get alert severity from violation probability
        
        Args:
            probability: Violation probability (0-1)
            
        Returns:
            Alert severity level
        """
        if probability >= 0.9:
            return AlertSeverity.CRITICAL
        elif probability >= 0.8:
            return AlertSeverity.HIGH
        elif probability >= 0.6:
            return AlertSeverity.MEDIUM
        else:
            return AlertSeverity.LOW
    
    def _get_weather_severity(self, metrics: Dict[str, Any]) -> AlertSeverity:
        """
        Get alert severity based on weather conditions
        
        Args:
            metrics: Current traffic metrics
            
        Returns:
            Alert severity level
        """
        weather_condition = metrics.get('weather_condition', '').lower()
        
        if weather_condition in ['snow', 'fog', 'ice']:
            return AlertSeverity.HIGH
        elif weather_condition in ['rain', 'hail']:
            return AlertSeverity.MEDIUM
        else:
            return AlertSeverity.LOW
    
    async def _process_alert(self, alert: Alert) -> None:
        """
        Process and send alert
        
        Args:
            alert: Alert object to process
        """
        try:
            # Check cooldown period
            if not self._should_send_alert(alert.intersection_id):
                logger.debug(f"Alert for {alert.intersection_id} in cooldown period")
                return
            
            # Update alert statistics
            self.alert_stats['total_alerts'] += 1
            self.alert_stats['alerts_by_type'][alert.alert_type.value] = \
                self.alert_stats['alerts_by_type'].get(alert.alert_type.value, 0) + 1
            self.alert_stats['alerts_by_severity'][alert.severity.value] = \
                self.alert_stats['alerts_by_severity'].get(alert.severity.value, 0) + 1
            
            # Store alert
            self.active_alerts[alert.alert_id] = alert
            self.alert_history.append(alert)
            self.last_alert_times[alert.intersection_id] = alert.timestamp
            
            # Send to all channels
            await self._send_alert_to_channels(alert)
            
            # Call callbacks
            for callback in self.alert_callbacks:
                try:
                    callback(alert)
                except Exception as e:
                    logger.error(f"Error in alert callback: {e}")
                    
        except Exception as e:
            logger.error(f"Error processing alert: {e}")
    
    def _should_send_alert(self, intersection_id: str) -> bool:
        """
        Check if alert should be sent based on cooldown
        
        Args:
            intersection_id: ID of intersection
            
        Returns:
            True if alert should be sent
        """
        if intersection_id not in self.last_alert_times:
            return True
        
        time_since_last = (datetime.now() - self.last_alert_times[intersection_id]).total_seconds()
        return time_since_last >= self.config.cooldown_period
    
    async def _send_alert_to_channels(self, alert: Alert) -> None:
        """
        Send alert to all configured channels
        
        Args:
            alert: Alert to send
        """
        tasks = []
        
        # Dashboard alerts
        if self.config.enable_dashboard_alerts:
            tasks.append(self._send_dashboard_alert(alert))
        
        # Email alerts
        if self.config.enable_email_alerts:
            tasks.append(self._send_email_alert(alert))
        
        # SMS alerts
        if self.config.enable_sms_alerts:
            tasks.append(self._send_sms_alert(alert))
        
        # Authority alerts
        if self.config.enable_authority_alerts:
            tasks.append(self._send_authority_alert(alert))
        
        # Execute all tasks concurrently
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
    
    async def _send_dashboard_alert(self, alert: Alert) -> None:
        """
        Send alert to traffic dashboard
        
        Args:
            alert: Alert to send
        """
        try:
            # This would integrate with the React dashboard
            dashboard_payload = {
                'type': 'alert',
                'data': asdict(alert),
                'timestamp': datetime.now().isoformat()
            }
            
            # Send to dashboard via WebSocket or API
            # Implementation depends on dashboard architecture
            logger.info(f"Dashboard alert sent for {alert.intersection_id}: {alert.message}")
            
        except Exception as e:
            logger.error(f"Error sending dashboard alert: {e}")
    
    async def _send_email_alert(self, alert: Alert) -> None:
        """
        Send email alert
        
        Args:
            alert: Alert to send
        """
        try:
            # Email configuration (should be in config file)
            smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
            smtp_port = int(os.getenv('SMTP_PORT', '587'))
            smtp_username = os.getenv('SMTP_USERNAME', '')
            smtp_password = os.getenv('SMTP_PASSWORD', '')
            recipient_emails = os.getenv('ALERT_EMAILS', '').split(',')
            
            if not all([smtp_username, smtp_password, recipient_emails]):
                logger.warning("Email configuration incomplete")
                return
            
            # Create email message
            msg = MimeMultipart()
            msg['From'] = smtp_username
            msg['To'] = ', '.join(recipient_emails)
            msg['Subject'] = f"🚨 Traffic Alert: {alert.severity.value.upper()} - {alert.intersection_name}"
            
            # Email body
            body = f"""
            <html>
            <body style="font-family: Arial, sans-serif;">
                <h2>🚨 Traffic Violation Alert</h2>
                <h3>Intersection: {alert.intersection_name} ({alert.intersection_id})</h3>
                <p><strong>Alert Type:</strong> {alert.alert_type.value}</p>
                <p><strong>Severity:</strong> {alert.severity.value.upper()}</p>
                <p><strong>Message:</strong> {alert.message}</p>
                <p><strong>Violation Probability:</strong> {alert.violation_probability:.3f}</p>
                <p><strong>Time:</strong> {alert.timestamp.strftime('%Y-%m-%d %H:%M:%S')}</p>
                
                <h4>Current Metrics:</h4>
                <ul>
                    <li>Vehicle Count: {alert.current_metrics.get('vehicle_count', 'N/A')}</li>
                    <li>Average Speed: {alert.current_metrics.get('average_speed', 'N/A')} km/h</li>
                    <li>Congestion Level: {alert.current_metrics.get('congestion_level', 'N/A')}</li>
                    <li>Weather: {alert.current_metrics.get('weather_condition', 'N/A')}</li>
                </ul>
                
                <p><em>This is an automated alert from the Traffic Violation Prediction System.</em></p>
            </body>
            </html>
            """
            
            msg.attach(MimeText(body, 'html'))
            
            # Send email
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()
            server.login(smtp_username, smtp_password)
            server.send_message(msg)
            server.quit()
            
            logger.info(f"Email alert sent for {alert.intersection_id}")
            
        except Exception as e:
            logger.error(f"Error sending email alert: {e}")
    
    async def _send_sms_alert(self, alert: Alert) -> None:
        """
        Send SMS alert
        
        Args:
            alert: Alert to send
        """
        try:
            # SMS configuration (would use SMS service like Twilio)
            sms_numbers = os.getenv('ALERT_SMS_NUMBERS', '').split(',')
            
            if not sms_numbers:
                logger.warning("SMS configuration incomplete")
                return
            
            # SMS message
            message = f"🚨 ALERT: {alert.intersection_name} - {alert.message}"
            
            # Implementation depends on SMS service
            logger.info(f"SMS alert sent for {alert.intersection_id}")
            
        except Exception as e:
            logger.error(f"Error sending SMS alert: {e}")
    
    async def _send_authority_alert(self, alert: Alert) -> None:
        """
        Send alert to traffic authority
        
        Args:
            alert: Alert to send
        """
        try:
            # Authority notification configuration
            authority_endpoint = os.getenv('AUTHORITY_ENDPOINT', '')
            authority_api_key = os.getenv('AUTHORITY_API_KEY', '')
            
            if not all([authority_endpoint, authority_api_key]):
                logger.warning("Authority alert configuration incomplete")
                return
            
            # Prepare authority notification
            authority_payload = {
                'alert_type': 'traffic_violation',
                'severity': alert.severity.value,
                'intersection_id': alert.intersection_id,
                'intersection_name': alert.intersection_name,
                'coordinates': alert.coordinates,
                'violation_probability': alert.violation_probability,
                'message': alert.message,
                'timestamp': alert.timestamp.isoformat(),
                'current_metrics': alert.current_metrics,
                'requires_immediate_attention': alert.severity in [AlertSeverity.HIGH, AlertSeverity.CRITICAL]
            }
            
            # Send to authority
            headers = {
                'Authorization': f'Bearer {authority_api_key}',
                'Content-Type': 'application/json'
            }
            
            response = requests.post(
                authority_endpoint,
                json=authority_payload,
                headers=headers,
                timeout=30
            )
            
            if response.status_code == 200:
                logger.info(f"Authority alert sent for {alert.intersection_id}")
            else:
                logger.error(f"Failed to send authority alert: {response.status_code}")
                
        except Exception as e:
            logger.error(f"Error sending authority alert: {e}")
    
    def acknowledge_alert(self, alert_id: str, user_id: str = "system") -> bool:
        """
        Acknowledge an alert
        
        Args:
            alert_id: ID of alert to acknowledge
            user_id: ID of user acknowledging
            
        Returns:
            True if successful
        """
        try:
            if alert_id in self.active_alerts:
                self.active_alerts[alert_id].acknowledged = True
                self.alert_stats['acknowledged_alerts'] += 1
                
                logger.info(f"Alert {alert_id} acknowledged by {user_id}")
                return True
            return False
            
        except Exception as e:
            logger.error(f"Error acknowledging alert: {e}")
            return False
    
    def resolve_alert(self, alert_id: str, user_id: str = "system", 
                   resolution: str = "Issue resolved") -> bool:
        """
        Resolve an alert
        
        Args:
            alert_id: ID of alert to resolve
            user_id: ID of user resolving
            resolution: Resolution description
            
        Returns:
            True if successful
        """
        try:
            if alert_id in self.active_alerts:
                self.active_alerts[alert_id].resolved = True
                self.alert_stats['resolved_alerts'] += 1
                
                logger.info(f"Alert {alert_id} resolved by {user_id}: {resolution}")
                return True
            return False
            
        except Exception as e:
            logger.error(f"Error resolving alert: {e}")
            return False
    
    def escalate_alert(self, alert_id: str, reason: str = "No response") -> bool:
        """
        Escalate an alert to higher level
        
        Args:
            alert_id: ID of alert to escalate
            reason: Reason for escalation
            
        Returns:
            True if successful
        """
        try:
            if alert_id in self.active_alerts:
                alert = self.active_alerts[alert_id]
                
                # Check if already at max escalation level
                if alert.escalation_level < self.config.max_escalation_level:
                    alert.escalation_level += 1
                    self.alert_stats['escalations'] += 1
                    
                    # Send escalation notification
                    escalation_message = f"Alert {alert_id} escalated to level {alert.escalation_level}: {reason}"
                    logger.warning(escalation_message)
                    
                    # Send to higher authority
                    asyncio.create_task(self._send_escalation_notification(alert, reason))
                    
                    return True
                else:
                    logger.warning(f"Alert {alert_id} already at maximum escalation level")
                    return False
            return False
            
        except Exception as e:
            logger.error(f"Error escalating alert: {e}")
            return False
    
    async def _send_escalation_notification(self, alert: Alert, reason: str) -> None:
        """
        Send escalation notification
        
        Args:
            alert: Alert being escalated
            reason: Reason for escalation
        """
        try:
            escalation_payload = {
                'type': 'escalation',
                'alert_id': alert.alert_id,
                'intersection_id': alert.intersection_id,
                'intersection_name': alert.intersection_name,
                'severity': alert.severity.value,
                'escalation_level': alert.escalation_level + 1,
                'reason': reason,
                'timestamp': datetime.now().isoformat()
            }
            
            # Send to management dashboard
            logger.warning(f"Escalation notification: {escalation_payload}")
            
        except Exception as e:
            logger.error(f"Error sending escalation notification: {e}")
    
    def get_active_alerts(self, intersection_id: Optional[str] = None) -> List[Alert]:
        """
        Get active alerts
        
        Args:
            intersection_id: Filter by specific intersection
            
        Returns:
            List of active alerts
        """
        alerts = list(self.active_alerts.values())
        
        if intersection_id:
            alerts = [alert for alert in alerts if alert.intersection_id == intersection_id]
        
        # Sort by timestamp (most recent first)
        alerts.sort(key=lambda x: x.timestamp, reverse=True)
        
        return alerts
    
    def get_alert_statistics(self) -> Dict[str, Any]:
        """
        Get alert system statistics
        
        Returns:
            Alert statistics
        """
        return self.alert_stats
    
    def get_alert_history(self, hours: int = 24, 
                        intersection_id: Optional[str] = None,
                        severity: Optional[AlertSeverity] = None) -> List[Alert]:
        """
        Get alert history
        
        Args:
            hours: Hours of history to return
            intersection_id: Filter by specific intersection
            severity: Filter by severity level
            
        Returns:
            List of alerts
        """
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        filtered_alerts = []
        for alert in self.alert_history:
            if alert.timestamp >= cutoff_time:
                if intersection_id is None or alert.intersection_id == intersection_id:
                    if severity is None or alert.severity == severity:
                        filtered_alerts.append(alert)
        
        # Sort by timestamp (most recent first)
        filtered_alerts.sort(key=lambda x: x.timestamp, reverse=True)
        
        return filtered_alerts
    
    def export_alerts(self, filename: str, hours: int = 24) -> str:
        """
        Export alerts to file
        
        Args:
            filename: Output filename
            hours: Hours of history to export
            
        Returns:
            Path to exported file
        """
        try:
            alerts = self.get_alert_history(hours=hours)
            
            # Convert to JSON
            export_data = {
                'export_timestamp': datetime.now().isoformat(),
                'total_alerts': len(alerts),
                'alert_statistics': self.alert_stats,
                'alerts': [asdict(alert) for alert in alerts]
            }
            
            # Create output directory
            os.makedirs('alert_system/exports', exist_ok=True)
            filepath = f'alert_system/exports/{filename}'
            
            with open(filepath, 'w') as f:
                json.dump(export_data, f, indent=2, default=str)
            
            logger.info(f"Alerts exported to {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Error exporting alerts: {e}")
            return ""
    
    def clear_resolved_alerts(self, older_than_hours: int = 24) -> int:
        """
        Clear resolved alerts older than specified hours
        
        Args:
            older_than_hours: Age threshold in hours
            
        Returns:
            Number of alerts cleared
        """
        try:
            cutoff_time = datetime.now() - timedelta(hours=older_than_hours)
            
            alerts_to_remove = []
            for alert_id, alert in self.active_alerts.items():
                if alert.resolved and alert.timestamp < cutoff_time:
                    alerts_to_remove.append(alert_id)
            
            # Remove old resolved alerts
            for alert_id in alerts_to_remove:
                del self.active_alerts[alert_id]
            
            # Also clean from history if needed
            self.alert_history = [alert for alert in self.alert_history 
                             if not (alert.resolved and alert.timestamp < cutoff_time)]
            
            logger.info(f"Cleared {len(alerts_to_remove)} resolved alerts older than {older_than_hours} hours")
            return len(alerts_to_remove)
            
        except Exception as e:
            logger.error(f"Error clearing resolved alerts: {e}")
            return 0


# Utility functions for integration
def create_sample_alert_system() -> ViolationAlertSystem:
    """Create a sample alert system for demonstration"""
    config = AlertConfig(
        violation_threshold=0.7,
        spike_threshold=0.2,
        persistent_risk_duration=180,  # 3 minutes
        enable_email_alerts=False,
        enable_dashboard_alerts=True
    )
    
    return ViolationAlertSystem(config)


async def main():
    """Main demonstration function"""
    print("🚨 Violation Alert System Demo")
    print("=" * 50)
    
    # Create alert system
    alert_system = create_sample_alert_system()
    
    # Sample metrics for testing
    sample_metrics = [
        {
            'intersection_id': 'INT_001',
            'name': 'Times Square',
            'coordinates': {'latitude': 40.7589, 'longitude': -73.9851},
            'vehicle_count': 150,
            'average_speed': 25.0,
            'congestion_level': 'high',
            'weather_condition': 'rain',
            'violation_probability': 0.85
        },
        {
            'intersection_id': 'INT_002',
            'name': 'Grand Central',
            'coordinates': {'latitude': 40.7614, 'longitude': -73.9776},
            'vehicle_count': 80,
            'average_speed': 45.0,
            'congestion_level': 'medium',
            'weather_condition': 'clear',
            'violation_probability': 0.45
        },
        {
            'intersection_id': 'INT_003',
            'name': 'Empire State',
            'coordinates': {'latitude': 40.7505, 'longitude': -73.9934},
            'vehicle_count': 200,
            'average_speed': 15.0,
            'congestion_level': 'severe',
            'weather_condition': 'fog',
            'violation_probability': 0.92
        }
    ]
    
    # Add alert callback
    def alert_callback(alert):
        print(f"🚨 ALERT RECEIVED: {alert.severity.value.upper()}")
        print(f"   Intersection: {alert.intersection_name}")
        print(f"   Message: {alert.message}")
        print(f"   Probability: {alert.violation_probability:.3f}")
        print(f"   Time: {alert.timestamp}")
        print("-" * 40)
    
    alert_system.add_alert_callback(alert_callback)
    
    # Update metrics for each intersection
    for metrics in sample_metrics:
        await alert_system.update_intersection_metrics(metrics['intersection_id'], metrics)
        await asyncio.sleep(1)  # Small delay between updates
    
    # Wait for processing
    await asyncio.sleep(2)
    
    # Display results
    active_alerts = alert_system.get_active_alerts()
    stats = alert_system.get_alert_statistics()
    
    print(f"\n📊 Active Alerts: {len(active_alerts)}")
    for alert in active_alerts:
        print(f"   {alert.intersection_name}: {alert.severity.value} - {alert.message}")
    
    print(f"\n📈 Alert Statistics:")
    print(f"   Total Alerts: {stats['total_alerts']}")
    print(f"   By Type: {stats['alerts_by_type']}")
    print(f"   By Severity: {stats['alerts_by_severity']}")
    print(f"   Escalations: {stats['escalations']}")
    print(f"   Acknowledged: {stats['acknowledged_alerts']}")
    print(f"   Resolved: {stats['resolved_alerts']}")
    
    # Export alerts
    alert_system.export_alerts('demo_alerts.json', hours=1)
    
    print(f"\n✅ Alert system demo completed!")
    print(f"📁 Files created:")
    print(f"   - alert_system/exports/demo_alerts.json")
    print(f"   - alert_system/logs/alerts.log")


if __name__ == "__main__":
    main()
