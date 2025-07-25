from django.db import models
from django.utils import timezone
import uuid

class MQL5Signal(models.Model):
    """
    Alkuperäinen signaali joka tulee ulkopuolelta
    (TradingView, Telegram, Email, jne.)
    """
    
    # Unique identifier
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Signal source info
    source_name = models.CharField(
        max_length=100,
        help_text="e.g., 'TradingView', 'Telegram Bot', 'Email Parser', 'PURE_EA'"
    )
    
    # PURE EA specific fields (optional, only for EA signals)
    ea_name = models.CharField(
        max_length=50, 
        blank=True, 
        null=True,
        help_text="EA name for PURE EA signals"
    )
    ea_version = models.CharField(
        max_length=20, 
        blank=True, 
        null=True,
        help_text="EA version for PURE EA signals"
    )
    signal_type = models.CharField(
        max_length=50, 
        blank=True, 
        null=True,
        help_text="Signal type for PURE EA (e.g., BOS_RETEST)"
    )
    
    # Raw signal data
    symbol = models.CharField(max_length=20, help_text="e.g., EURUSD, GBPUSD")
    direction = models.CharField(
        max_length=4, 
        choices=[('BUY', 'Buy'), ('SELL', 'Sell')]
    )
    
    # Price levels from signal
    entry_price = models.DecimalField(
        max_digits=10, 
        decimal_places=5,
        help_text="Suggested entry price"
    )
    stop_loss = models.DecimalField(
        max_digits=10, 
        decimal_places=5,
        help_text="Suggested stop loss"
    )
    take_profit = models.DecimalField(
        max_digits=10, 
        decimal_places=5,
        help_text="Suggested take profit"
    )
    
    # Signal metadata
    signal_strength = models.CharField(
        max_length=10,
        choices=[
            ('weak', 'Weak'),
            ('medium', 'Medium'),
            ('strong', 'Strong'),
        ],
        default='medium'
    )
    
    # Timing
    received_at = models.DateTimeField(auto_now_add=True)
    signal_timestamp = models.DateTimeField(
        help_text="When the signal was originally created"
    )
    
    # Processing status
    STATUS_CHOICES = [
        ('pending', 'Pending Manual Review'),
        ('pending_analysis', 'Pending AI Analysis'),
        ('approved', 'Approved for Trading'),
        ('rejected', 'Rejected'),
        ('executed', 'Trade Executed'),
        ('expired', 'Signal Expired'),
    ]
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    
    rejection_reason = models.TextField(
        blank=True,
        help_text="Why signal was rejected"
    )
    
    # Timeframe settings
    TIMEFRAME_CHOICES = [
        ('H4/H1', 'H4/H1 - Daily Swing Trading'),
        ('H1/M15', 'H1/M15 - Intraday Trading'),
        ('M15/M5', 'M15/M5 - Short Term Scalping'),
        ('M15/M3', 'M15/M3 - Micro Scalping'),
        ('M5/M1', 'M5/M1 - Ultra Fast Scalping'),
        ('D1/H4', 'D1/H4 - Position Trading'),
    ]
    
    timeframe_combination = models.CharField(
        max_length=10,
        choices=TIMEFRAME_CHOICES,
        default='H1/M15',
        help_text="Higher/Lower timeframe combination"
    )
    
    timeframe_higher = models.CharField(
        max_length=5,
        default='H1',
        help_text="Higher timeframe for trend analysis"
    )
    
    timeframe_lower = models.CharField(
        max_length=5,
        default='M15',
        help_text="Lower timeframe for entry signals"
    )
    
    # Raw data backup
    raw_signal_data = models.JSONField(
        blank=True,
        null=True,
        help_text="Original signal data as received"
    )
    
    class Meta:
        ordering = ['-received_at']
        verbose_name = "MQL5 Signal"
        verbose_name_plural = "MQL5 Signals"
    
    def __str__(self):
        return f"{self.source_name}: {self.direction} {self.symbol} @ {self.entry_price}"
    
    def calculate_risk_reward_ratio(self):
        """Calculate Risk:Reward ratio"""
        try:
            # Check if all required fields have values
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
    
    def is_valid_signal(self):
        """Check if signal has valid price levels"""
        try:
            rr_ratio = self.calculate_risk_reward_ratio()
            return rr_ratio and rr_ratio >= 1.0
        except:
            return False
    
    def get_timeframe_display(self):
        """Get formatted timeframe display"""
        return f"{self.timeframe_higher}/{self.timeframe_lower}"
    
    def save(self, *args, **kwargs):
        """Override save to auto-populate timeframe fields"""
        if self.timeframe_combination and not self.timeframe_higher:
            # Auto-populate higher/lower from combination
            if '/' in self.timeframe_combination:
                higher, lower = self.timeframe_combination.split('/')
                self.timeframe_higher = higher
                self.timeframe_lower = lower
        super().save(*args, **kwargs)