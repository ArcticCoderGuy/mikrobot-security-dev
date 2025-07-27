"""
SIMPLIFIED DJANGO MODELS - U-Cell 3 & 4 Backend Architecture
80% complexity reduction while preserving Session #14 trading capability

CORE MODELS (3):
1. MQL5Signal - Signal reception and processing
2. UserSettings - User configuration  
3. UCellProcessCapability - Above Robust™ quality (Cp/Cpk ≥ 3.0)

Removed 5+ over-engineered models for maintainability
"""

from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
import uuid


class MQL5Signal(models.Model):
    """
    CORE MODEL 1: Signal reception and processing
    Simplified from multiple validation/execution models
    """
    
    # Unique identifier
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Signal source info
    source_name = models.CharField(
        max_length=100,
        help_text="e.g., 'TradingView', 'Telegram Bot', 'PURE_EA'"
    )
    
    # EA specific fields (for Session #14 compatibility)
    ea_name = models.CharField(max_length=50, blank=True, null=True)
    ea_version = models.CharField(max_length=20, blank=True, null=True)
    signal_type = models.CharField(max_length=50, blank=True, null=True)
    
    # Core trading data
    symbol = models.CharField(max_length=20, help_text="e.g., EURUSD, BTCUSD")
    direction = models.CharField(
        max_length=4, 
        choices=[('BUY', 'Buy'), ('SELL', 'Sell')]
    )
    
    # Price levels
    entry_price = models.DecimalField(max_digits=10, decimal_places=5)
    stop_loss = models.DecimalField(max_digits=10, decimal_places=5)
    take_profit = models.DecimalField(max_digits=10, decimal_places=5)
    
    # Signal strength and processing
    signal_strength = models.CharField(
        max_length=10,
        choices=[('weak', 'Weak'), ('medium', 'Medium'), ('strong', 'Strong')],
        default='medium'
    )
    
    # Simplified status tracking (merged from multiple models)
    STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('approved', 'Approved for Trading'),
        ('executed', 'Trade Executed'),
        ('rejected', 'Rejected'),
        ('completed', 'Trade Completed'),
    ]
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    
    # Execution tracking (simplified from UCellExecution)
    mt5_ticket = models.BigIntegerField(null=True, blank=True, help_text="MT5 order ticket")
    executed_price = models.DecimalField(max_digits=10, decimal_places=5, null=True, blank=True)
    profit_loss = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Risk management (simplified from UCellRiskAssessment)  
    position_size = models.DecimalField(max_digits=8, decimal_places=3, default=0.01)
    risk_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Quality metrics (simplified)
    processing_time_ms = models.FloatField(null=True, blank=True)
    confidence_score = models.DecimalField(max_digits=5, decimal_places=3, null=True, blank=True)
    
    # Timing
    received_at = models.DateTimeField(auto_now_add=True)
    signal_timestamp = models.DateTimeField(default=timezone.now)
    executed_at = models.DateTimeField(null=True, blank=True)
    
    # Raw data backup
    raw_signal_data = models.JSONField(blank=True, null=True)
    
    class Meta:
        ordering = ['-received_at']
        verbose_name = "MQL5 Signal"
        verbose_name_plural = "MQL5 Signals"
    
    def __str__(self):
        return f"{self.source_name}: {self.direction} {self.symbol} @ {self.entry_price}"
    
    def calculate_risk_reward_ratio(self):
        """Calculate Risk:Reward ratio for Session #14 compatibility"""
        try:
            if not all([self.entry_price, self.stop_loss, self.take_profit]):
                return None
                
            if self.direction == 'BUY':
                risk = float(self.entry_price) - float(self.stop_loss)
                reward = float(self.take_profit) - float(self.entry_price)
            else:  # SELL
                risk = float(self.stop_loss) - float(self.entry_price)
                reward = float(self.entry_price) - float(self.take_profit)
            
            if risk > 0:
                return round(reward / risk, 2)
        except (ValueError, ZeroDivisionError, TypeError):
            pass
        return None
    
    def is_profitable(self):
        """Check if completed trade was profitable"""
        return self.profit_loss and self.profit_loss > 0


class UserSettings(models.Model):
    """
    CORE MODEL 2: User configuration for trading parameters
    Essential for Session #14 trading functionality
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='settings')
    
    # Core trading settings
    currency_pair = models.CharField(max_length=10, default='EURUSD')
    risk_percentage = models.DecimalField(max_digits=4, decimal_places=2, default=1.0)
    
    # Enterprise strategy settings (Session #8 compatibility)
    stop_loss_level = models.DecimalField(
        max_digits=4, decimal_places=2, default=0.28,
        help_text='Fibonacci stop loss level (0.15, 0.28, 0.50, 0.63)'
    )
    weekly_profit_threshold = models.DecimalField(
        max_digits=4, decimal_places=1, default=10.0,
        help_text='Weekly profit % threshold for 1:2 R:R upgrade'
    )
    
    # Trading sessions
    trade_london = models.BooleanField(default=True)
    trade_new_york = models.BooleanField(default=True)
    trade_tokyo = models.BooleanField(default=False)
    
    # Notifications (simplified)
    notification_email = models.EmailField(blank=True, null=True)
    telegram_enabled = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'user_settings'
        verbose_name = 'User Settings'
        verbose_name_plural = 'User Settings'
    
    def __str__(self):
        return f"{self.user.username} - {self.currency_pair} ({self.risk_percentage}%)"


class UCellProcessCapability(models.Model):
    """
    CORE MODEL 3: Above Robust™ quality measurement (Cp/Cpk ≥ 3.0)
    Essential for Six Sigma compliance and performance monitoring
    """
    
    # Analysis details
    capability_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    process_name = models.CharField(max_length=50)
    
    # Core capability indices (Above Robust™ requirement)
    cp = models.FloatField(help_text="Process capability")
    cpk = models.FloatField(help_text="Process capability index (target ≥ 3.0)")
    
    # Six Sigma metrics
    sigma_level = models.FloatField()
    dpmo = models.FloatField(help_text="Defects per million opportunities")
    sample_size = models.IntegerField()
    
    # Quality assessment
    QUALITY_STATUS_CHOICES = [
        ('EXCELLENT', 'Excellent (Cpk ≥ 3.0)'),
        ('GOOD', 'Good (Cpk ≥ 2.0)'), 
        ('MARGINAL', 'Marginal (Cpk ≥ 1.33)'),
        ('POOR', 'Poor (Cpk < 1.33)'),
    ]
    
    quality_status = models.CharField(max_length=20, choices=QUALITY_STATUS_CHOICES)
    meets_above_robust = models.BooleanField(
        default=False, 
        help_text="Meets Above Robust™ standard (Cpk ≥ 3.0)"
    )
    
    # Performance summary (simplified from multiple health models)
    system_latency_ms = models.FloatField(default=0, help_text="Average response time")
    throughput_signals_hour = models.FloatField(default=0, help_text="Signals processed per hour")
    error_rate_percent = models.FloatField(default=0, help_text="Error rate percentage")
    
    # Financial performance (simplified from trading models)
    total_profit_loss = models.DecimalField(
        max_digits=12, decimal_places=2, default=0,
        help_text="Total P&L for measurement period"
    )
    win_rate_percent = models.FloatField(default=0, help_text="Winning trades percentage")
    
    # Analysis period
    measurement_period_hours = models.FloatField()
    analysis_timestamp = models.DateTimeField()
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "U-Cell Process Capability"
        verbose_name_plural = "U-Cell Process Capabilities"
        ordering = ['-analysis_timestamp']
    
    def __str__(self):
        return f"{self.process_name}: Cpk={self.cpk:.3f}, σ={self.sigma_level:.1f}"
    
    def is_above_robust(self):
        """Check if process meets Above Robust™ standard"""
        return self.cpk >= 3.0
    
    def get_quality_grade(self):
        """Get quality grade based on Cpk value"""
        if self.cpk >= 3.0:
            return "ABOVE ROBUST™"
        elif self.cpk >= 2.0:
            return "SIX SIGMA"
        elif self.cpk >= 1.33:
            return "ACCEPTABLE"
        else:
            return "NEEDS IMPROVEMENT"