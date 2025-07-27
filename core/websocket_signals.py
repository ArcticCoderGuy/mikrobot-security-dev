"""
WebSocket Signal Broadcasting System
Session #10 - Real-time Enterprise Strategy and U-Cell Updates
"""

from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from datetime import datetime, timezone
import json
import logging

logger = logging.getLogger(__name__)

class WebSocketBroadcaster:
    """
    Central broadcasting system for WebSocket updates
    Integrates with existing MikroBot systems for real-time updates
    """
    
    def __init__(self):
        self.channel_layer = get_channel_layer()
        
    def broadcast_sync(self, group_name, message_type, data):
        """Synchronous broadcast for use in Django views/signals"""
        if self.channel_layer:
            async_to_sync(self.channel_layer.group_send)(
                group_name,
                {
                    'type': message_type,
                    'data': data,
                    'timestamp': datetime.now(timezone.utc).isoformat()
                }
            )
    
    async def broadcast_async(self, group_name, message_type, data):
        """Asynchronous broadcast for use in async contexts"""
        if self.channel_layer:
            await self.channel_layer.group_send(
                group_name,
                {
                    'type': message_type,
                    'data': data,
                    'timestamp': datetime.now(timezone.utc).isoformat()
                }
            )


# Global broadcaster instance
broadcaster = WebSocketBroadcaster()


class EnterpriseUpdater:
    """
    Enterprise Strategy real-time updates
    Integrates with Captain Picard's trading system from Session #8
    """
    
    @staticmethod
    def broadcast_weekly_goal_progress(pair, current_profit, target_profit, week_start):
        """Broadcast weekly goal progress for a currency pair"""
        progress_percent = (current_profit / target_profit * 100) if target_profit > 0 else 0
        
        data = {
            'type': 'weekly_goal_progress',
            'pair': pair,
            'current_profit': float(current_profit),
            'target_profit': float(target_profit),
            'progress_percent': round(progress_percent, 2),
            'week_start': week_start.isoformat() if week_start else None,
            'status': 'on_track' if progress_percent >= 80 else 'behind' if progress_percent < 50 else 'moderate'
        }
        
        broadcaster.broadcast_sync('enterprise', 'weekly_goal_update', data)
        logger.info(f"Enterprise: Weekly goal progress {pair}: {progress_percent:.1f}%")
    
    @staticmethod
    def broadcast_phase_transition(pair, old_phase, new_phase, trigger_reason):
        """Broadcast enterprise phase transitions (1:1 → 1:2 trades)"""
        data = {
            'type': 'phase_transition',
            'pair': pair,
            'old_phase': old_phase,
            'new_phase': new_phase,
            'trigger_reason': trigger_reason,
            'transition_time': datetime.now(timezone.utc).isoformat(),
            'description': f"{pair} transitioned from {old_phase} to {new_phase}"
        }
        
        broadcaster.broadcast_sync('enterprise', 'phase_transition', data)
        broadcaster.broadcast_sync('notifications', 'broadcast_notification', {
            'message': f"Enterprise Strategy: {pair} entered {new_phase} mode",
            'level': 'success'
        })
        logger.info(f"Enterprise: Phase transition {pair}: {old_phase} → {new_phase}")
    
    @staticmethod
    def broadcast_atr_validation(pair, atr_value, is_safe, min_atr=4, max_atr=12):
        """Broadcast ATR validation results"""
        data = {
            'type': 'atr_validation',
            'pair': pair,
            'atr_value': float(atr_value),
            'is_safe': is_safe,
            'min_atr': min_atr,
            'max_atr': max_atr,
            'status': 'safe' if is_safe else 'unsafe',
            'message': f"ATR {atr_value:.1f} pips ({'within' if is_safe else 'outside'} safe range {min_atr}-{max_atr})"
        }
        
        broadcaster.broadcast_sync('enterprise', 'atr_validation', data)
        if not is_safe:
            broadcaster.broadcast_sync('notifications', 'broadcast_notification', {
                'message': f"Warning: {pair} ATR {atr_value:.1f} pips outside safe range",
                'level': 'warning'
            })
        logger.info(f"Enterprise: ATR validation {pair}: {atr_value:.1f} pips ({'safe' if is_safe else 'unsafe'})")
    
    @staticmethod
    def broadcast_fibonacci_update(pair, level, risk_reward_ratio, confidence):
        """Broadcast Fibonacci SL/TP level updates"""
        data = {
            'type': 'fibonacci_update',
            'pair': pair,
            'fibonacci_level': float(level),
            'fibonacci_percent': f"{level * 100:.1f}%",
            'risk_reward_ratio': float(risk_reward_ratio),
            'confidence': float(confidence),
            'description': f"Fibonacci {level} level with {risk_reward_ratio:.2f}:1 R/R"
        }
        
        broadcaster.broadcast_sync('enterprise', 'fibonacci_update', data)
        logger.info(f"Enterprise: Fibonacci update {pair}: {level} level, {risk_reward_ratio:.2f}:1 R/R")


class UCellUpdater:
    """
    U-Cell performance metrics real-time updates
    Integrates with Above Robust™ monitoring from Sessions #5-8
    """
    
    @staticmethod
    def broadcast_performance_metrics(cell_id, cell_name, cpk_value, processing_time_ms, throughput_per_sec):
        """Broadcast U-Cell performance metrics"""
        status = 'FACTORY' if cpk_value >= 3.0 else 'ROBUST' if cpk_value >= 2.0 else 'IMPROVING'
        grade = 'Above Robust™ Premium' if cpk_value >= 3.0 else 'Above Robust™' if cpk_value >= 2.0 else 'Standard'
        
        data = {
            'type': 'performance_metrics',
            'cell_id': int(cell_id),
            'cell_name': cell_name,
            'cpk_value': float(cpk_value),
            'processing_time_ms': float(processing_time_ms),
            'throughput_per_sec': float(throughput_per_sec),
            'status': status,
            'grade': grade,
            'timestamp': datetime.now(timezone.utc).isoformat()
        }
        
        broadcaster.broadcast_sync('ucell', 'metrics_update', data)
        
        # Alert if performance drops below Above Robust™ standards
        if cpk_value < 3.0:
            broadcaster.broadcast_sync('notifications', 'broadcast_notification', {
                'message': f"Alert: U-Cell {cell_id} ({cell_name}) Cp/Cpk dropped to {cpk_value:.2f}",
                'level': 'warning'
            })
        
        logger.info(f"U-Cell {cell_id}: Cp/Cpk {cpk_value:.2f}, {processing_time_ms:.1f}ms, {throughput_per_sec:.1f}/sec")
    
    @staticmethod
    def broadcast_factory_status(overall_cpk, total_throughput, error_rate, defect_prevention_rate):
        """Broadcast overall factory status"""
        factory_grade = 'Above Robust™ Factory' if overall_cpk >= 3.0 else 'Robust Factory' if overall_cpk >= 2.0 else 'Standard'
        
        data = {
            'type': 'factory_status',
            'overall_cpk': float(overall_cpk),
            'total_throughput': float(total_throughput),
            'error_rate': float(error_rate),
            'defect_prevention_rate': float(defect_prevention_rate),
            'factory_grade': factory_grade,
            'certification': 'ABOVE ROBUST™ CERTIFIED' if overall_cpk >= 3.0 else 'ROBUST CERTIFIED'
        }
        
        broadcaster.broadcast_sync('ucell', 'factory_status_update', data)
        logger.info(f"Factory Status: Cp/Cpk {overall_cpk:.2f}, {factory_grade}")


class TradingUpdater:
    """
    Trading signals and execution real-time updates
    """
    
    @staticmethod
    def broadcast_signal_received(signal_id, symbol, direction, signal_strength, source_name):
        """Broadcast new trading signal received"""
        data = {
            'type': 'signal_received',
            'signal_id': str(signal_id),
            'symbol': symbol,
            'direction': direction,
            'signal_strength': signal_strength,
            'source_name': source_name,
            'status': 'pending_analysis',
            'received_at': datetime.now(timezone.utc).isoformat()
        }
        
        broadcaster.broadcast_sync('trading', 'signal_update', data)
        broadcaster.broadcast_sync('notifications', 'broadcast_notification', {
            'message': f"New {signal_strength} {direction} signal for {symbol}",
            'level': 'info'
        })
        logger.info(f"Trading: New signal {signal_id} - {direction} {symbol} ({signal_strength})")
    
    @staticmethod
    def broadcast_signal_approved(signal_id, symbol, direction, entry_price, stop_loss, take_profit):
        """Broadcast signal approval for execution"""
        data = {
            'type': 'signal_approved',
            'signal_id': str(signal_id),
            'symbol': symbol,
            'direction': direction,
            'entry_price': float(entry_price),
            'stop_loss': float(stop_loss),
            'take_profit': float(take_profit),
            'status': 'approved_for_execution',
            'approved_at': datetime.now(timezone.utc).isoformat()
        }
        
        broadcaster.broadcast_sync('trading', 'signal_update', data)
        broadcaster.broadcast_sync('notifications', 'broadcast_notification', {
            'message': f"Signal approved: {direction} {symbol} @ {entry_price}",
            'level': 'success'
        })
        logger.info(f"Trading: Signal approved {signal_id} - {direction} {symbol} @ {entry_price}")
    
    @staticmethod
    def broadcast_trade_executed(trade_id, signal_id, symbol, direction, entry_price, volume, ticket):
        """Broadcast successful trade execution"""
        data = {
            'type': 'trade_executed',
            'trade_id': str(trade_id),
            'signal_id': str(signal_id),
            'symbol': symbol,
            'direction': direction,
            'entry_price': float(entry_price),
            'volume': float(volume),
            'ticket': int(ticket),
            'status': 'active',
            'executed_at': datetime.now(timezone.utc).isoformat()
        }
        
        broadcaster.broadcast_sync('trading', 'execution_update', data)
        broadcaster.broadcast_sync('account', 'trade_update', data)
        broadcaster.broadcast_sync('notifications', 'broadcast_notification', {
            'message': f"Trade executed: {direction} {volume} {symbol} @ {entry_price}",
            'level': 'success'
        })
        logger.info(f"Trading: Trade executed {trade_id} - {direction} {volume} {symbol} @ {entry_price}")
    
    @staticmethod
    def broadcast_trade_closed(trade_id, symbol, direction, close_price, profit_loss, close_reason):
        """Broadcast trade closure"""
        profit_status = 'profit' if profit_loss > 0 else 'loss' if profit_loss < 0 else 'breakeven'
        
        data = {
            'type': 'trade_closed',
            'trade_id': str(trade_id),
            'symbol': symbol,
            'direction': direction,
            'close_price': float(close_price),
            'profit_loss': float(profit_loss),
            'close_reason': close_reason,
            'profit_status': profit_status,
            'closed_at': datetime.now(timezone.utc).isoformat()
        }
        
        broadcaster.broadcast_sync('trading', 'execution_update', data)
        broadcaster.broadcast_sync('account', 'trade_update', data)
        
        notification_level = 'success' if profit_loss > 0 else 'warning' if profit_loss < 0 else 'info'
        broadcaster.broadcast_sync('notifications', 'broadcast_notification', {
            'message': f"Trade closed: {symbol} {profit_status} {abs(profit_loss):.2f} USD",
            'level': notification_level
        })
        logger.info(f"Trading: Trade closed {trade_id} - {symbol} {profit_status} {profit_loss:.2f} USD")


class AccountUpdater:
    """
    Account balance and P&L real-time updates
    """
    
    @staticmethod
    def broadcast_balance_update(balance, equity, margin, free_margin, margin_level):
        """Broadcast account balance update"""
        data = {
            'type': 'balance_update',
            'balance': float(balance),
            'equity': float(equity),
            'margin': float(margin),
            'free_margin': float(free_margin),
            'margin_level': float(margin_level),
            'currency': 'USD',
            'updated_at': datetime.now(timezone.utc).isoformat()
        }
        
        broadcaster.broadcast_sync('account', 'balance_update', data)
        
        # Alert if margin level is low
        if margin_level < 200 and margin > 0:
            broadcaster.broadcast_sync('notifications', 'broadcast_notification', {
                'message': f"Warning: Low margin level {margin_level:.1f}%",
                'level': 'warning'
            })
        
        logger.info(f"Account: Balance {balance:.2f}, Equity {equity:.2f}, Margin Level {margin_level:.1f}%")
    
    @staticmethod
    def broadcast_daily_pnl(daily_profit, daily_trades, win_rate, total_pips):
        """Broadcast daily P&L summary"""
        data = {
            'type': 'daily_pnl',
            'daily_profit': float(daily_profit),
            'daily_trades': int(daily_trades),
            'win_rate': float(win_rate),
            'total_pips': float(total_pips),
            'date': datetime.now(timezone.utc).date().isoformat(),
            'updated_at': datetime.now(timezone.utc).isoformat()
        }
        
        broadcaster.broadcast_sync('account', 'daily_summary', data)
        logger.info(f"Account: Daily P&L {daily_profit:.2f} USD, {daily_trades} trades, {win_rate:.1f}% win rate")


# Export updater classes for use throughout the application
__all__ = [
    'WebSocketBroadcaster',
    'EnterpriseUpdater', 
    'UCellUpdater',
    'TradingUpdater',
    'AccountUpdater',
    'broadcaster'
]