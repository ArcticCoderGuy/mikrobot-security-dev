# Vercel-compatible Django models for MikroBot signals
# Simplified models without complex dependencies

from django.db import models
from django.utils import timezone
import uuid

class MQL5Signal(models.Model):
    """Simplified trading signal model for Vercel deployment"""
    
    # Signal identification
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    ea_name = models.CharField(max_length=100, default="MikroBot_BOS")
    ea_version = models.CharField(max_length=20, default="1.04")
    
    # Signal data
    symbol = models.CharField(max_length=20)
    direction = models.CharField(max_length=10)  # BUY/SELL
    confidence = models.FloatField(default=0.0)
    trigger_price = models.FloatField(null=True, blank=True)
    
    # Timestamps
    timestamp = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Status tracking
    status = models.CharField(max_length=20, default="PENDING")
    
    class Meta:
        db_table = 'signals_mql5signal'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.symbol} {self.direction} @ {self.confidence}"

class TradeExecution(models.Model):
    """Simplified trade execution tracking"""
    
    signal = models.ForeignKey(MQL5Signal, on_delete=models.CASCADE, related_name='executions')
    order_id = models.BigIntegerField(null=True, blank=True)
    status = models.CharField(max_length=20, default="PENDING")
    entry_price = models.FloatField(null=True, blank=True)
    volume = models.FloatField(default=0.01)
    profit = models.FloatField(default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'signals_tradeexecution'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Trade {self.order_id} - {self.status}"