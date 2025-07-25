"""
Alert & Notification System - Above Robust™ Real-time Alerting
Lean Six Sigma Quality Gates with Multi-channel Notifications
"""
import logging
import time
import smtplib
import json
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, asdict
from decimal import Decimal
from enum import Enum
from email.mime.text import MimeText
from email.mime.multipart import MimeMultipart
from django.core.cache import cache
from django.conf import settings
import requests

from trading.models import Trade
from signals.models import MQL5Signal

logger = logging.getLogger(__name__)

class AlertSeverity(Enum):
    """Alert severity levels"""
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    INFO = "INFO"

class AlertChannel(Enum):
    """Notification channels"""
    EMAIL = "email"
    TELEGRAM = "telegram"
    DISCORD = "discord"
    WEBHOOK = "webhook" 
    LOG = "log"
    DASHBOARD = "dashboard"

@dataclass
class AlertRule:
    """Alert rule configuration"""
    rule_id: str
    name: str
    description: str
    condition: str  # Python expression
    severity: AlertSeverity
    channels: List[AlertChannel]
    cooldown_minutes: int = 5
    max_alerts_per_hour: int = 10
    enabled: bool = True
    
@dataclass
class Alert:
    """Alert instance"""
    alert_id: str
    rule_id: str
    severity: AlertSeverity
    title: str
    message: str
    data: Dict[str, Any]
    timestamp: datetime
    channels_sent: List[AlertChannel] = None
    acknowledged: bool = False
    resolved: bool = False
    
    def __post_init__(self):
        if self.channels_sent is None:
            self.channels_sent = []

@dataclass
class NotificationConfig:
    """Notification channel configuration"""
    email_smtp_server: str = "smtp.gmail.com"
    email_smtp_port: int = 587
    email_username: str = ""
    email_password: str = ""
    email_recipients: List[str] = None
    telegram_bot_token: str = ""
    telegram_chat_id: str = ""
    discord_webhook_url: str = ""
    webhook_urls: List[str] = None
    
    def __post_init__(self):
        if self.email_recipients is None:
            self.email_recipients = []
        if self.webhook_urls is None:
            self.webhook_urls = []

class AlertNotificationSystem:
    """
    Above Robust™ Alert & Notification System
    Real-time monitoring with intelligent alerting and multi-channel notifications
    """
    
    def __init__(self, config: Optional[NotificationConfig] = None):
        self.config = config or self._load_config_from_settings()
        self.alert_rules = self._initialize_alert_rules()
        self.active_alerts = []
        self.alert_history = []
        self.notification_stats = {
            'total_alerts': 0,
            'alerts_by_severity': {severity.value: 0 for severity in AlertSeverity},
            'alerts_by_channel': {channel.value: 0 for channel in AlertChannel},
            'failed_notifications': 0,
            'last_alert_time': None
        }
        
        logger.info("Alert & Notification System initialized with Above Robust™ standards")
    
    def check_all_conditions(self) -> List[Alert]:
        """
        Check all alert conditions and generate alerts
        """
        try:
            new_alerts = []
            
            for rule in self.alert_rules.values():
                if not rule.enabled:
                    continue
                
                try:
                    # Check if rule is in cooldown
                    if self._is_rule_in_cooldown(rule.rule_id):
                        continue
                    
                    # Check if rule has exceeded hourly limit
                    if self._has_exceeded_hourly_limit(rule.rule_id):
                        continue
                    
                    # Evaluate condition
                    condition_met = self._evaluate_condition(rule.condition)
                    
                    if condition_met:
                        alert = self._create_alert_from_rule(rule)
                        new_alerts.append(alert)
                        self._record_rule_activation(rule.rule_id)
                        
                except Exception as e:
                    logger.error(f"Error evaluating rule {rule.rule_id}: {e}")
            
            # Process new alerts
            for alert in new_alerts:
                self._process_alert(alert)
            
            return new_alerts
            
        except Exception as e:
            logger.error(f"Error checking alert conditions: {e}")
            return []
    
    def send_custom_alert(self, title: str, message: str, severity: AlertSeverity,
                         channels: List[AlertChannel], data: Dict[str, Any] = None) -> bool:
        """
        Send custom alert with specified parameters
        """
        try:
            alert = Alert(
                alert_id=f"custom_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}",
                rule_id="custom",
                severity=severity,
                title=title,
                message=message,
                data=data or {},
                timestamp=datetime.now()
            )
            
            # Send to specified channels
            success = True
            for channel in channels:
                try:
                    channel_success = self._send_to_channel(alert, channel)
                    if channel_success:
                        alert.channels_sent.append(channel)
                    else:
                        success = False
                except Exception as e:
                    logger.error(f"Failed to send alert to {channel.value}: {e}")
                    success = False
            
            # Store alert
            self.active_alerts.append(alert)
            self.alert_history.append(alert)
            
            # Update stats
            self._update_notification_stats(alert)
            
            logger.info(f"Custom alert sent: {title} - Severity: {severity.value} - Channels: {[c.value for c in channels]}")
            
            return success
            
        except Exception as e:
            logger.error(f"Error sending custom alert: {e}")
            return False
    
    def send_trade_alert(self, trade: Trade, alert_type: str, additional_data: Dict[str, Any] = None) -> bool:
        """
        Send trade-specific alert
        """
        try:
            # Determine severity based on alert type
            severity_map = {
                'trade_opened': AlertSeverity.INFO,
                'trade_closed': AlertSeverity.INFO,
                'stop_loss_hit': AlertSeverity.MEDIUM,
                'take_profit_hit': AlertSeverity.LOW,
                'high_drawdown': AlertSeverity.HIGH,
                'risk_limit_exceeded': AlertSeverity.CRITICAL,
                'execution_failed': AlertSeverity.HIGH
            }
            
            severity = severity_map.get(alert_type, AlertSeverity.MEDIUM)
            
            # Create alert message
            title = f"Trade Alert: {alert_type.replace('_', ' ').title()}"
            message = self._format_trade_alert_message(trade, alert_type, additional_data)
            
            # Determine channels based on severity
            channels = self._get_channels_for_severity(severity)
            
            # Prepare data
            data = {
                'trade_id': str(trade.id),
                'symbol': trade.symbol,
                'direction': trade.direction,
                'lot_size': float(trade.lot_size or 0),
                'entry_price': float(trade.entry_price or 0),
                'current_pnl': float(trade.profit_loss or 0),
                'alert_type': alert_type
            }
            
            if additional_data:
                data.update(additional_data)
            
            return self.send_custom_alert(title, message, severity, channels, data)
            
        except Exception as e:
            logger.error(f"Error sending trade alert: {e}")
            return False
    
    def send_system_alert(self, component: str, status: str, details: str, 
                         severity: AlertSeverity = AlertSeverity.HIGH) -> bool:
        """
        Send system health alert
        """
        try:
            title = f"System Alert: {component} {status}"
            message = f"Component: {component}\\nStatus: {status}\\nDetails: {details}\\nTime: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            
            channels = self._get_channels_for_severity(severity)
            
            data = {
                'component': component,
                'status': status,
                'details': details,
                'alert_category': 'system'
            }
            
            return self.send_custom_alert(title, message, severity, channels, data)
            
        except Exception as e:
            logger.error(f"Error sending system alert: {e}")
            return False
    
    def send_quality_alert(self, process_name: str, metric_name: str, current_value: float,
                          threshold: float, severity: AlertSeverity = AlertSeverity.MEDIUM) -> bool:
        """
        Send quality control alert
        """
        try:
            title = f"Quality Alert: {process_name} - {metric_name}"
            message = (f"Process: {process_name}\\n"
                      f"Metric: {metric_name}\\n"
                      f"Current Value: {current_value:.3f}\\n"
                      f"Threshold: {threshold:.3f}\\n"
                      f"Deviation: {((current_value - threshold) / threshold * 100):.1f}%\\n"
                      f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
            channels = self._get_channels_for_severity(severity)
            
            data = {
                'process_name': process_name,
                'metric_name': metric_name,
                'current_value': current_value,
                'threshold': threshold,
                'deviation_percent': (current_value - threshold) / threshold * 100,
                'alert_category': 'quality'
            }
            
            return self.send_custom_alert(title, message, severity, channels, data)
            
        except Exception as e:
            logger.error(f"Error sending quality alert: {e}")
            return False
    
    def _load_config_from_settings(self) -> NotificationConfig:
        """Load notification configuration from Django settings"""
        try:
            notification_settings = getattr(settings, 'NOTIFICATION_CONFIG', {})
            
            return NotificationConfig(
                email_smtp_server=notification_settings.get('email_smtp_server', 'smtp.gmail.com'),
                email_smtp_port=notification_settings.get('email_smtp_port', 587),
                email_username=notification_settings.get('email_username', ''),
                email_password=notification_settings.get('email_password', ''),
                email_recipients=notification_settings.get('email_recipients', []),
                telegram_bot_token=notification_settings.get('telegram_bot_token', ''),
                telegram_chat_id=notification_settings.get('telegram_chat_id', ''),
                discord_webhook_url=notification_settings.get('discord_webhook_url', ''),
                webhook_urls=notification_settings.get('webhook_urls', [])
            )
            
        except Exception as e:
            logger.error(f"Error loading notification config: {e}")
            return NotificationConfig()
    
    def _initialize_alert_rules(self) -> Dict[str, AlertRule]:
        """Initialize Above Robust™ alert rules"""
        rules = {}
        
        # Critical System Alerts
        rules['mt5_connection_failed'] = AlertRule(
            rule_id='mt5_connection_failed',
            name='MT5 Connection Failed',
            description='MT5 connection pool has no healthy connections',
            condition='mt5_healthy_connections == 0',
            severity=AlertSeverity.CRITICAL,
            channels=[AlertChannel.EMAIL, AlertChannel.TELEGRAM, AlertChannel.DASHBOARD],
            cooldown_minutes=1,
            max_alerts_per_hour=20
        )
        
        # Risk Management Alerts
        rules['daily_risk_exceeded'] = AlertRule(
            rule_id='daily_risk_exceeded',
            name='Daily Risk Limit Exceeded',
            description='Daily risk budget has exceeded 2% limit',
            condition='daily_risk_percent > 2.0',
            severity=AlertSeverity.CRITICAL,
            channels=[AlertChannel.EMAIL, AlertChannel.TELEGRAM, AlertChannel.DISCORD],
            cooldown_minutes=15,
            max_alerts_per_hour=4
        )
        
        rules['high_drawdown'] = AlertRule(
            rule_id='high_drawdown',
            name='High Account Drawdown',
            description='Account drawdown exceeded 5%',
            condition='account_drawdown_percent > 5.0',
            severity=AlertSeverity.HIGH,
            channels=[AlertChannel.EMAIL, AlertChannel.TELEGRAM],
            cooldown_minutes=30,
            max_alerts_per_hour=2
        )
        
        # Quality Control Alerts
        rules['cpk_below_standard'] = AlertRule(
            rule_id='cpk_below_standard',
            name='Process Capability Below Standard',
            description='Process Cpk below Above Robust™ standard of 3.0',
            condition='min_process_cpk < 3.0',
            severity=AlertSeverity.HIGH,
            channels=[AlertChannel.EMAIL, AlertChannel.DASHBOARD],
            cooldown_minutes=60,
            max_alerts_per_hour=1
        )
        
        rules['execution_latency_high'] = AlertRule(
            rule_id='execution_latency_high',
            name='High Execution Latency',
            description='Trade execution latency exceeded 100ms SLA',
            condition='average_execution_latency_ms > 100.0',
            severity=AlertSeverity.MEDIUM,
            channels=[AlertChannel.DASHBOARD, AlertChannel.LOG],
            cooldown_minutes=10,
            max_alerts_per_hour=6
        )
        
        # Performance Alerts
        rules['low_win_rate'] = AlertRule(
            rule_id='low_win_rate',
            name='Low Win Rate',
            description='Win rate dropped below 50% for the day',
            condition='daily_win_rate < 0.5 and total_trades_today > 5',
            severity=AlertSeverity.MEDIUM,
            channels=[AlertChannel.EMAIL, AlertChannel.DASHBOARD],
            cooldown_minutes=120,
            max_alerts_per_hour=1
        )
        
        # Information Alerts
        rules['trading_milestone'] = AlertRule(
            rule_id='trading_milestone',
            name='Trading Milestone Reached',
            description='Daily profit target or trade count milestone reached',
            condition='daily_profit > 100.0 or total_trades_today >= 10',
            severity=AlertSeverity.INFO,
            channels=[AlertChannel.TELEGRAM, AlertChannel.DASHBOARD],
            cooldown_minutes=240,
            max_alerts_per_hour=1
        )
        
        return rules
    
    def _evaluate_condition(self, condition: str) -> bool:
        """
        Safely evaluate alert condition
        """
        try:
            # Get current system metrics for condition evaluation
            context = self._get_evaluation_context()
            
            # Use eval with restricted context for safety
            result = eval(condition, {"__builtins__": {}}, context)
            return bool(result)
            
        except Exception as e:
            logger.error(f"Error evaluating condition '{condition}': {e}")
            return False
    
    def _get_evaluation_context(self) -> Dict[str, Any]:
        """
        Get current system metrics for condition evaluation
        """
        try:
            # This would get real-time metrics from various components
            # For now, we'll use cached/simulated data
            
            # Get cached metrics
            mt5_pool_stats = cache.get('mt5_pool_stats', {})
            account_info = cache.get('account_info', {})
            daily_trading = cache.get('daily_trading_performance', {})
            quality_metrics = cache.get('quality_metrics', {})
            
            context = {
                # MT5 Connection metrics
                'mt5_healthy_connections': mt5_pool_stats.get('healthy_connections', 0),
                'mt5_total_connections': mt5_pool_stats.get('total_connections', 0),
                'mt5_success_rate': mt5_pool_stats.get('overall_success_rate', 1.0),
                
                # Account metrics
                'account_balance': account_info.get('balance', 100000.0),
                'account_equity': account_info.get('equity', 100000.0),
                'account_drawdown_percent': account_info.get('drawdown_percentage', 0.0),
                'account_margin_usage': account_info.get('margin_usage_percentage', 0.0),
                
                # Trading performance
                'daily_risk_percent': daily_trading.get('total_risk_used_percent', 0.0),
                'daily_profit': daily_trading.get('total_pnl', 0.0),
                'daily_win_rate': daily_trading.get('win_rate', 0.0) / 100.0,
                'total_trades_today': daily_trading.get('total_trades', 0),
                'open_positions': daily_trading.get('open_positions', 0),
                
                # Quality metrics
                'min_process_cpk': min([
                    metrics.get('cpk_value', 3.0) 
                    for metrics in quality_metrics.get('process_capabilities', {}).values()
                ] + [3.0]),
                'average_execution_latency_ms': quality_metrics.get('execution_performance', {}).get('average_latency_ms', 0.0),
                'overall_quality_score': quality_metrics.get('overall_quality_score', 1.0),
                
                # System health
                'system_health_score': cache.get('system_health', {}).get('overall_health_score', 1.0),
                
                # Time-based context
                'current_hour': datetime.now().hour,
                'is_trading_hours': 7 <= datetime.now().hour <= 21,  # London/NY sessions
            }
            
            return context
            
        except Exception as e:
            logger.error(f"Error getting evaluation context: {e}")
            return {}
    
    def _create_alert_from_rule(self, rule: AlertRule) -> Alert:
        """Create alert instance from rule"""
        context = self._get_evaluation_context()
        
        # Generate dynamic message based on context
        message = self._generate_alert_message(rule, context)
        
        return Alert(
            alert_id=f"{rule.rule_id}_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}",
            rule_id=rule.rule_id,
            severity=rule.severity,
            title=rule.name,
            message=message,
            data=context,
            timestamp=datetime.now()
        )
    
    def _generate_alert_message(self, rule: AlertRule, context: Dict[str, Any]) -> str:
        """Generate contextual alert message"""
        base_message = rule.description
        
        # Add relevant context based on rule type
        if 'mt5' in rule.rule_id:
            base_message += f"\\nHealthy connections: {context.get('mt5_healthy_connections', 0)}/{context.get('mt5_total_connections', 0)}"
        
        elif 'risk' in rule.rule_id:
            base_message += f"\\nCurrent daily risk: {context.get('daily_risk_percent', 0):.2f}%"
            base_message += f"\\nOpen positions: {context.get('open_positions', 0)}"
        
        elif 'drawdown' in rule.rule_id:
            base_message += f"\\nCurrent drawdown: {context.get('account_drawdown_percent', 0):.2f}%"
            base_message += f"\\nAccount balance: ${context.get('account_balance', 0):,.2f}"
        
        elif 'cpk' in rule.rule_id:
            base_message += f"\\nMinimum Cpk: {context.get('min_process_cpk', 0):.2f}"
        
        elif 'latency' in rule.rule_id:
            base_message += f"\\nAverage latency: {context.get('average_execution_latency_ms', 0):.2f}ms"
        
        elif 'win_rate' in rule.rule_id:
            base_message += f"\\nCurrent win rate: {context.get('daily_win_rate', 0)*100:.1f}%"
            base_message += f"\\nTrades today: {context.get('total_trades_today', 0)}"
        
        elif 'milestone' in rule.rule_id:
            base_message += f"\\nDaily profit: ${context.get('daily_profit', 0):.2f}"
            base_message += f"\\nTrades completed: {context.get('total_trades_today', 0)}"
        
        base_message += f"\\nTime: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        
        return base_message
    
    def _process_alert(self, alert: Alert):
        """Process and send alert through configured channels"""
        try:
            # Get rule configuration
            rule = self.alert_rules.get(alert.rule_id)
            if not rule:
                logger.error(f"Rule not found for alert {alert.alert_id}")
                return
            
            # Send to configured channels
            for channel in rule.channels:
                try:
                    success = self._send_to_channel(alert, channel)
                    if success:
                        alert.channels_sent.append(channel)
                except Exception as e:
                    logger.error(f"Failed to send alert {alert.alert_id} to {channel.value}: {e}")
                    self.notification_stats['failed_notifications'] += 1
            
            # Store alert
            self.active_alerts.append(alert)
            self.alert_history.append(alert)
            
            # Update statistics
            self._update_notification_stats(alert)
            
            logger.info(f"Alert processed: {alert.title} - Severity: {alert.severity.value} - Channels: {[c.value for c in alert.channels_sent]}")
            
        except Exception as e:
            logger.error(f"Error processing alert {alert.alert_id}: {e}")
    
    def _send_to_channel(self, alert: Alert, channel: AlertChannel) -> bool:
        """Send alert to specific channel"""
        try:
            if channel == AlertChannel.EMAIL:
                return self._send_email(alert)
            elif channel == AlertChannel.TELEGRAM:
                return self._send_telegram(alert)
            elif channel == AlertChannel.DISCORD:
                return self._send_discord(alert)
            elif channel == AlertChannel.WEBHOOK:
                return self._send_webhook(alert)
            elif channel == AlertChannel.LOG:
                return self._send_log(alert)
            elif channel == AlertChannel.DASHBOARD:
                return self._send_dashboard(alert)
            else:
                logger.warning(f"Unknown channel: {channel}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending to channel {channel.value}: {e}")
            return False
    
    def _send_email(self, alert: Alert) -> bool:
        """Send alert via email"""
        try:
            if not self.config.email_recipients or not self.config.email_username:
                return False
            
            msg = MimeMultipart()
            msg['From'] = self.config.email_username
            msg['To'] = ', '.join(self.config.email_recipients)
            msg['Subject'] = f"[{alert.severity.value}] {alert.title}"
            
            body = f"""
            Alert: {alert.title}
            Severity: {alert.severity.value}
            Time: {alert.timestamp.strftime('%Y-%m-%d %H:%M:%S')}
            
            Message:
            {alert.message}
            
            Data:
            {json.dumps(alert.data, indent=2, default=str)}
            
            --
            MikroBot Alert System
            """
            
            msg.attach(MimeText(body, 'plain'))
            
            server = smtplib.SMTP(self.config.email_smtp_server, self.config.email_smtp_port)
            server.starttls()
            server.login(self.config.email_username, self.config.email_password)
            server.send_message(msg)
            server.quit()
            
            return True
            
        except Exception as e:
            logger.error(f"Email send error: {e}")
            return False
    
    def _send_telegram(self, alert: Alert) -> bool:
        """Send alert via Telegram"""
        try:
            if not self.config.telegram_bot_token or not self.config.telegram_chat_id:
                return False
            
            # Format message for Telegram
            emoji_map = {
                AlertSeverity.CRITICAL: "🚨",
                AlertSeverity.HIGH: "⚠️",
                AlertSeverity.MEDIUM: "📊",
                AlertSeverity.LOW: "ℹ️",
                AlertSeverity.INFO: "💡"
            }
            
            emoji = emoji_map.get(alert.severity, "📊")
            
            message = f"""
{emoji} *{alert.title}*
Severity: `{alert.severity.value}`
Time: `{alert.timestamp.strftime('%Y-%m-%d %H:%M:%S')}`

{alert.message}
            """.strip()
            
            url = f"https://api.telegram.org/bot{self.config.telegram_bot_token}/sendMessage"
            data = {
                'chat_id': self.config.telegram_chat_id,
                'text': message,
                'parse_mode': 'Markdown'
            }
            
            response = requests.post(url, data=data, timeout=10)
            return response.status_code == 200
            
        except Exception as e:
            logger.error(f"Telegram send error: {e}")
            return False
    
    def _send_discord(self, alert: Alert) -> bool:
        """Send alert via Discord webhook"""
        try:
            if not self.config.discord_webhook_url:
                return False
            
            # Discord color codes for severity
            color_map = {
                AlertSeverity.CRITICAL: 15158332,  # Red
                AlertSeverity.HIGH: 15105570,      # Orange
                AlertSeverity.MEDIUM: 15844367,    # Yellow
                AlertSeverity.LOW: 5763719,        # Blue
                AlertSeverity.INFO: 5763719        # Blue
            }
            
            embed = {
                "title": alert.title,
                "description": alert.message,
                "color": color_map.get(alert.severity, 5763719),
                "timestamp": alert.timestamp.isoformat(),
                "fields": [
                    {
                        "name": "Severity",
                        "value": alert.severity.value,
                        "inline": True
                    },
                    {
                        "name": "Alert ID",
                        "value": alert.alert_id,
                        "inline": True
                    }
                ]
            }
            
            data = {
                "username": "MikroBot Alert System",
                "embeds": [embed]
            }
            
            response = requests.post(
                self.config.discord_webhook_url,
                json=data,
                timeout=10
            )
            
            return response.status_code == 204
            
        except Exception as e:
            logger.error(f"Discord send error: {e}")
            return False
    
    def _send_webhook(self, alert: Alert) -> bool:
        """Send alert via webhook"""
        try:
            if not self.config.webhook_urls:
                return False
            
            payload = {
                "alert_id": alert.alert_id,
                "rule_id": alert.rule_id,
                "severity": alert.severity.value,
                "title": alert.title,
                "message": alert.message,
                "timestamp": alert.timestamp.isoformat(),
                "data": alert.data
            }
            
            success_count = 0
            for url in self.config.webhook_urls:
                try:
                    response = requests.post(url, json=payload, timeout=10)
                    if response.status_code == 200:
                        success_count += 1
                except Exception as e:
                    logger.error(f"Webhook send error to {url}: {e}")
            
            return success_count > 0
            
        except Exception as e:
            logger.error(f"Webhook send error: {e}")
            return False
    
    def _send_log(self, alert: Alert) -> bool:
        """Log alert to system logs"""
        try:
            log_level_map = {
                AlertSeverity.CRITICAL: logger.critical,
                AlertSeverity.HIGH: logger.error,
                AlertSeverity.MEDIUM: logger.warning,
                AlertSeverity.LOW: logger.info,
                AlertSeverity.INFO: logger.info
            }
            
            log_func = log_level_map.get(alert.severity, logger.info)
            log_func(f"ALERT: {alert.title} - {alert.message}")
            
            return True
            
        except Exception as e:
            logger.error(f"Log send error: {e}")
            return False
    
    def _send_dashboard(self, alert: Alert) -> bool:
        """Send alert to dashboard (via cache)"""
        try:
            # Store alert in cache for dashboard pickup
            dashboard_alerts = cache.get('dashboard_alerts', [])
            dashboard_alerts.append(asdict(alert))
            
            # Keep only last 50 alerts
            dashboard_alerts = dashboard_alerts[-50:]
            
            cache.set('dashboard_alerts', dashboard_alerts, timeout=3600)
            return True
            
        except Exception as e:
            logger.error(f"Dashboard send error: {e}")
            return False
    
    def _format_trade_alert_message(self, trade: Trade, alert_type: str, 
                                  additional_data: Dict[str, Any]) -> str:
        """Format trade-specific alert message"""
        message = f"Trade {alert_type.replace('_', ' ').title()}\\n"
        message += f"Symbol: {trade.symbol}\\n"
        message += f"Direction: {trade.direction}\\n"
        message += f"Lot Size: {trade.lot_size}\\n"
        message += f"Entry Price: {trade.entry_price}\\n"
        
        if trade.profit_loss:
            message += f"P&L: ${trade.profit_loss:.2f}\\n"
        
        if additional_data:
            for key, value in additional_data.items():
                message += f"{key.replace('_', ' ').title()}: {value}\\n"
        
        return message
    
    def _get_channels_for_severity(self, severity: AlertSeverity) -> List[AlertChannel]:
        """Get appropriate channels for alert severity"""
        if severity == AlertSeverity.CRITICAL:
            return [AlertChannel.EMAIL, AlertChannel.TELEGRAM, AlertChannel.DISCORD, AlertChannel.DASHBOARD]
        elif severity == AlertSeverity.HIGH:
            return [AlertChannel.EMAIL, AlertChannel.TELEGRAM, AlertChannel.DASHBOARD]
        elif severity == AlertSeverity.MEDIUM:
            return [AlertChannel.TELEGRAM, AlertChannel.DASHBOARD]
        elif severity == AlertSeverity.LOW:
            return [AlertChannel.DASHBOARD]
        else:  # INFO
            return [AlertChannel.DASHBOARD, AlertChannel.LOG]
    
    def _is_rule_in_cooldown(self, rule_id: str) -> bool:
        """Check if rule is in cooldown period"""
        cache_key = f"alert_cooldown_{rule_id}"
        return cache.get(cache_key, False)
    
    def _has_exceeded_hourly_limit(self, rule_id: str) -> bool:
        """Check if rule has exceeded hourly alert limit"""
        cache_key = f"alert_hourly_count_{rule_id}"
        current_count = cache.get(cache_key, 0)
        rule = self.alert_rules.get(rule_id)
        
        if rule and current_count >= rule.max_alerts_per_hour:
            return True
        return False
    
    def _record_rule_activation(self, rule_id: str):
        """Record rule activation for cooldown and rate limiting"""
        rule = self.alert_rules.get(rule_id)
        if not rule:
            return
        
        # Set cooldown
        cooldown_key = f"alert_cooldown_{rule_id}"
        cache.set(cooldown_key, True, timeout=rule.cooldown_minutes * 60)
        
        # Increment hourly counter
        hourly_key = f"alert_hourly_count_{rule_id}"
        current_count = cache.get(hourly_key, 0)
        cache.set(hourly_key, current_count + 1, timeout=3600)  # 1 hour
    
    def _update_notification_stats(self, alert: Alert):
        """Update notification statistics"""
        self.notification_stats['total_alerts'] += 1
        self.notification_stats['alerts_by_severity'][alert.severity.value] += 1
        self.notification_stats['last_alert_time'] = alert.timestamp.isoformat()
        
        for channel in alert.channels_sent:
            self.notification_stats['alerts_by_channel'][channel.value] += 1
    
    def get_notification_stats(self) -> Dict[str, Any]:
        """Get comprehensive notification statistics"""
        return {
            **self.notification_stats,
            'active_alerts_count': len(self.active_alerts),
            'alert_history_count': len(self.alert_history),
            'enabled_rules_count': sum(1 for rule in self.alert_rules.values() if rule.enabled),
            'total_rules_count': len(self.alert_rules)
        }
    
    def acknowledge_alert(self, alert_id: str) -> bool:
        """Acknowledge an active alert"""
        try:
            for alert in self.active_alerts:
                if alert.alert_id == alert_id:
                    alert.acknowledged = True
                    logger.info(f"Alert acknowledged: {alert_id}")
                    return True
            return False
        except Exception as e:
            logger.error(f"Error acknowledging alert {alert_id}: {e}")
            return False
    
    def resolve_alert(self, alert_id: str) -> bool:
        """Mark alert as resolved"""
        try:
            for alert in self.active_alerts:
                if alert.alert_id == alert_id:
                    alert.resolved = True
                    alert.acknowledged = True
                    logger.info(f"Alert resolved: {alert_id}")
                    return True
            return False
        except Exception as e:
            logger.error(f"Error resolving alert {alert_id}: {e}")
            return False

# Global alert system instance
_alert_system: Optional[AlertNotificationSystem] = None

def get_alert_system() -> AlertNotificationSystem:
    """Get global alert system instance"""
    global _alert_system
    if _alert_system is None:
        _alert_system = AlertNotificationSystem()
    return _alert_system