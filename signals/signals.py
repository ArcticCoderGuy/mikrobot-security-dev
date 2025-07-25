"""
Django signals for automated trading execution
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import MQL5Signal
from trading.mt5_executor import MT5Executor
import logging

logger = logging.getLogger(__name__)

@receiver(post_save, sender=MQL5Signal)
def execute_approved_signal(sender, instance, **kwargs):
    """
    Automatically execute trade when signal is approved
    """
    # Only execute if status just changed to approved and not already executed
    if instance.status == 'approved':
        try:
            # Check if already processed
            if hasattr(instance, '_signal_processed'):
                return  # Skip if already processed in this session
            
            # Mark as processed to prevent double execution
            instance._signal_processed = True
            
            logger.info(f"Executing approved signal: {instance}")
            
            # Initialize MT5 executor
            executor = MT5Executor()
            if not executor.connect():
                logger.error("Failed to connect to MT5")
                instance.status = 'failed'
                instance.rejection_reason = "MT5 connection failed"
                instance.save()
                return
            
            # Calculate position size (default 0.01 lot)
            volume = 0.01
            
            # Execute trade using the correct method
            from decimal import Decimal
            result = executor.execute_trade_from_signal(instance, Decimal(str(volume)))
            
            if result.success:
                instance.status = 'executed'
                # Create Trade record
                from trading.models import Trade
                Trade.objects.create(
                    signal=instance,
                    mt5_ticket=result.ticket,
                    symbol=instance.symbol,
                    action=instance.direction,
                    volume=Decimal(str(volume)),
                    entry_price=result.actual_entry_price,
                    stop_loss=instance.stop_loss,
                    take_profit=instance.take_profit,
                    status='opened'
                )
                logger.info(f"Trade executed successfully: {result.ticket}")
            else:
                instance.status = 'failed'
                instance.rejection_reason = result.error_message
                logger.error(f"Trade execution failed: {result.error_message}")
            
            instance.save()
            
        except Exception as e:
            logger.error(f"Error executing signal: {e}")
            instance.status = 'failed'
            instance.rejection_reason = str(e)
            instance.save()