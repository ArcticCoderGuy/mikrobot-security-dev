# WebSocket Real-time Broadcasting Service
import asyncio
import json
import MetaTrader5 as mt5
from channels.layers import get_channel_layer
from django.utils import timezone
from signals.models import MQL5Signal
import logging

logger = logging.getLogger(__name__)

class WebSocketBroadcaster:
    """Service for broadcasting real-time MT5 data to WebSocket clients"""
    
    def __init__(self):
        self.channel_layer = get_channel_layer()
        self.is_running = False
        self.update_interval = 1.0  # 1 second updates
    
    async def start_broadcasting(self):
        """Start real-time data broadcasting"""
        if self.is_running:
            return
        
        self.is_running = True
        logger.info("🚀 Starting WebSocket real-time broadcasting")
        
        # Run multiple update tasks concurrently
        await asyncio.gather(
            self.broadcast_account_updates(),
            self.broadcast_trade_updates(),
            self.broadcast_system_status(),
            return_exceptions=True
        )
    
    async def stop_broadcasting(self):
        """Stop real-time data broadcasting"""
        self.is_running = False
        logger.info("🛑 Stopping WebSocket real-time broadcasting")
    
    async def broadcast_account_updates(self):
        """Broadcast account balance and equity updates"""
        previous_data = None
        
        while self.is_running:
            try:
                if mt5.initialize():
                    account_info = mt5.account_info()
                    if account_info:
                        current_data = {
                            'balance': account_info.balance,
                            'equity': account_info.equity,
                            'profit': account_info.profit,
                            'margin': account_info.margin,
                            'free_margin': account_info.margin_free,
                            'currency': account_info.currency,
                            'leverage': account_info.leverage,
                            'connected': True
                        }
                        
                        # Only broadcast if data changed
                        if current_data != previous_data:
                            await self.channel_layer.group_send(
                                'dashboard',
                                {
                                    'type': 'account_update',
                                    'data': current_data,
                                    'timestamp': timezone.now().isoformat()
                                }
                            )
                            
                            await self.channel_layer.group_send(
                                'account',
                                {
                                    'type': 'balance_update',
                                    'data': current_data,
                                    'timestamp': timezone.now().isoformat()
                                }
                            )
                            
                            previous_data = current_data
                            logger.debug(f"💰 Account update broadcasted: ${account_info.balance:.2f}")
                
                await asyncio.sleep(self.update_interval)
                
            except Exception as e:
                logger.error(f"Error broadcasting account updates: {e}")
                await asyncio.sleep(5)  # Wait longer on error
    
    async def broadcast_trade_updates(self):
        """Broadcast active trades and position updates"""
        previous_positions = {}
        
        while self.is_running:
            try:
                if mt5.initialize():
                    positions = mt5.positions_get()
                    current_positions = {}
                    
                    if positions:
                        for pos in positions:
                            position_data = {
                                'ticket': pos.ticket,
                                'symbol': pos.symbol,
                                'type': 'BUY' if pos.type == 0 else 'SELL',
                                'volume': pos.volume,
                                'price_open': pos.price_open,
                                'price_current': pos.price_current,
                                'profit': pos.profit,
                                'swap': pos.swap,
                                'comment': pos.comment,
                                'time_open': pos.time,
                            }
                            current_positions[pos.ticket] = position_data
                    
                    # Check for new, modified, or closed positions
                    if current_positions != previous_positions:
                        # Find new or modified positions
                        for ticket, position in current_positions.items():
                            if ticket not in previous_positions or position != previous_positions[ticket]:
                                await self.channel_layer.group_send(
                                    'dashboard',
                                    {
                                        'type': 'trade_update',
                                        'data': position,
                                        'action': 'update',
                                        'timestamp': timezone.now().isoformat()
                                    }
                                )
                        
                        # Find closed positions
                        for ticket in previous_positions:
                            if ticket not in current_positions:
                                await self.channel_layer.group_send(
                                    'dashboard',
                                    {
                                        'type': 'trade_update',
                                        'data': previous_positions[ticket],
                                        'action': 'closed',
                                        'timestamp': timezone.now().isoformat()
                                    }
                                )
                        
                        # Broadcast all active positions summary
                        await self.channel_layer.group_send(
                            'trading',
                            {
                                'type': 'execution_update',
                                'data': {
                                    'active_trades': len(current_positions),
                                    'positions': list(current_positions.values()),
                                },
                                'timestamp': timezone.now().isoformat()
                            }
                        )
                        
                        previous_positions = current_positions
                        logger.debug(f"📈 Trade updates broadcasted: {len(current_positions)} active")
                
                await asyncio.sleep(self.update_interval)
                
            except Exception as e:
                logger.error(f"Error broadcasting trade updates: {e}")
                await asyncio.sleep(5)
    
    async def broadcast_system_status(self):
        """Broadcast system health and status updates"""
        while self.is_running:
            try:
                # Check MT5 connection
                mt5_connected = False
                try:
                    mt5_connected = mt5.initialize() if mt5 else False
                except:
                    pass
                
                # Get recent signals count (today)
                from django.db import connection
                try:
                    recent_signals = MQL5Signal.objects.filter(
                        timestamp__date=timezone.now().date()
                    ).count()
                except:
                    recent_signals = 0
                
                system_status = {
                    'mt5_connected': mt5_connected,
                    'recent_signals_today': recent_signals,
                    'system_time': timezone.now().isoformat(),
                    'status': 'operational' if mt5_connected else 'degraded',
                    'services': {
                        'django_api': True,
                        'websocket_server': True,
                        'mt5_connection': mt5_connected,
                        'database': True,
                    }
                }
                
                await self.channel_layer.group_send(
                    'dashboard',
                    {
                        'type': 'system_status_update',
                        'data': system_status,
                        'timestamp': timezone.now().isoformat()
                    }
                )
                
                logger.debug(f"🔧 System status: {'✅' if mt5_connected else '❌'} MT5, {recent_signals} signals today")
                
                await asyncio.sleep(30)  # Update every 30 seconds
                
            except Exception as e:
                logger.error(f"Error broadcasting system status: {e}")
                await asyncio.sleep(30)
    
    async def broadcast_signal_update(self, signal_data):
        """Broadcast new signal updates immediately"""
        try:
            await self.channel_layer.group_send(
                'dashboard',
                {
                    'type': 'signal_update',
                    'data': signal_data,
                    'timestamp': timezone.now().isoformat()
                }
            )
            
            await self.channel_layer.group_send(
                'trading',
                {
                    'type': 'signal_update',
                    'data': signal_data,
                    'timestamp': timezone.now().isoformat()
                }
            )
            
            logger.info(f"📊 Signal broadcasted: {signal_data.get('symbol')} {signal_data.get('direction')}")
            
        except Exception as e:
            logger.error(f"Error broadcasting signal update: {e}")
    
    async def broadcast_notification(self, message, level='info'):
        """Broadcast notification to all connected clients"""
        try:
            notification_data = {
                'message': message,
                'level': level,
                'timestamp': timezone.now().isoformat()
            }
            
            await self.channel_layer.group_send(
                'notifications',
                {
                    'type': 'broadcast_notification',
                    'data': notification_data,
                    'timestamp': timezone.now().isoformat()
                }
            )
            
            logger.info(f"🔔 Notification broadcasted: {message}")
            
        except Exception as e:
            logger.error(f"Error broadcasting notification: {e}")

# Singleton broadcaster instance
broadcaster = WebSocketBroadcaster()

# Convenience functions for external use
async def start_realtime_broadcasting():
    """Start the real-time WebSocket broadcasting service"""
    await broadcaster.start_broadcasting()

async def stop_realtime_broadcasting():
    """Stop the real-time WebSocket broadcasting service"""
    await broadcaster.stop_broadcasting()

async def broadcast_signal(signal_data):
    """Broadcast a new signal update"""
    await broadcaster.broadcast_signal_update(signal_data)

async def broadcast_notification(message, level='info'):
    """Broadcast a notification"""
    await broadcaster.broadcast_notification(message, level)