"""
Weekly Risk-Reward Strategy Modifier for MikroBot Trading System

This module implements dynamic R:R strategy upgrades based on weekly performance:
- Track weekly PnL per symbol
- Upgrade from 1:1 to 1:2 R:R when 10% weekly profit achieved
- Break-even logic for 1:2 trades at 1:1 level
- Timezone-aware weekly resets (Monday 00:00 in major trading sessions)

Author: NorthFox1975 - FoxInTheCode.fi
Version: 1.0
"""

import json
import logging
from dataclasses import dataclass, asdict
from datetime import datetime, timezone, timedelta
from decimal import Decimal
from typing import Dict, List, Optional, Tuple, Any
from enum import Enum

import pytz
from django.conf import settings
from django.core.cache import cache
from django.utils import timezone as django_timezone

logger = logging.getLogger(__name__)

# ============================================================================
# CONSTANTS AND ENUMS
# ============================================================================

class RRStrategy(Enum):
    """Risk-Reward strategy types"""
    STANDARD_1_1 = "1:1"
    UPGRADED_1_2 = "1:2"
    
class TradingSession(Enum):
    """Major trading sessions for timezone awareness"""
    NEW_YORK = "America/New_York"
    LONDON = "Europe/London" 
    TOKYO = "Asia/Tokyo"

# Weekly profit threshold for R:R upgrade (10%)
WEEKLY_PROFIT_THRESHOLD = 10.0

# Break-even buffer to cover spread and commission (in pips)
BREAK_EVEN_BUFFER_PIPS = 2.0

# Cache TTL for weekly state (1 week in seconds)
WEEKLY_CACHE_TTL = 7 * 24 * 60 * 60

# Default trading session timezone
DEFAULT_TIMEZONE = TradingSession.NEW_YORK.value

# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class WeeklyPerformance:
    """Weekly performance data for a symbol"""
    symbol: str
    week_start: datetime
    week_end: datetime
    total_pnl_pct: float
    total_pnl_amount: Decimal
    trade_count: int
    winning_trades: int
    losing_trades: int
    current_rr_strategy: RRStrategy
    is_upgraded: bool
    upgrade_timestamp: Optional[datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return {
            'symbol': self.symbol,
            'week_start': self.week_start.isoformat() if self.week_start else None,
            'week_end': self.week_end.isoformat() if self.week_end else None,
            'total_pnl_pct': self.total_pnl_pct,
            'total_pnl_amount': float(self.total_pnl_amount),
            'trade_count': self.trade_count,
            'winning_trades': self.winning_trades,
            'losing_trades': self.losing_trades,
            'current_rr_strategy': self.current_rr_strategy.value,
            'is_upgraded': self.is_upgraded,
            'upgrade_timestamp': self.upgrade_timestamp.isoformat() if self.upgrade_timestamp else None
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'WeeklyPerformance':
        """Create from dictionary"""
        return cls(
            symbol=data['symbol'],
            week_start=datetime.fromisoformat(data['week_start']) if data['week_start'] else None,
            week_end=datetime.fromisoformat(data['week_end']) if data['week_end'] else None,
            total_pnl_pct=data['total_pnl_pct'],
            total_pnl_amount=Decimal(str(data['total_pnl_amount'])),
            trade_count=data['trade_count'],
            winning_trades=data['winning_trades'],
            losing_trades=data['losing_trades'],
            current_rr_strategy=RRStrategy(data['current_rr_strategy']),
            is_upgraded=data['is_upgraded'],
            upgrade_timestamp=datetime.fromisoformat(data['upgrade_timestamp']) if data.get('upgrade_timestamp') else None
        )

@dataclass
class BreakEvenCalculation:
    """Break-even calculation result for 1:2 R:R trades"""
    original_entry: Decimal
    original_sl: Decimal
    original_tp: Decimal
    breakeven_price: Decimal
    halfway_tp: Decimal  # 1:1 level where break-even triggers
    risk_amount: Decimal
    reward_amount: Decimal
    break_even_buffer_pips: float
    is_valid: bool
    reasoning: str

@dataclass
class RRUpgradeNotification:
    """Notification data for R:R strategy upgrades"""
    symbol: str
    old_strategy: RRStrategy
    new_strategy: RRStrategy
    weekly_pnl_pct: float
    upgrade_timestamp: datetime
    week_start: datetime
    trade_count: int
    message: str

# ============================================================================
# WEEKLY RISK STATE MANAGER
# ============================================================================

class WeeklyRiskStateManager:
    """Manages weekly risk-reward strategy state for all symbols"""
    
    def __init__(self, timezone_name: str = DEFAULT_TIMEZONE):
        self.timezone = pytz.timezone(timezone_name)
        self.cache_prefix = "weekly_risk_state"
        
    def get_current_week_bounds(self, reference_time: Optional[datetime] = None) -> Tuple[datetime, datetime]:
        """Get current week start (Monday 00:00) and end (Sunday 23:59) in trading timezone"""
        if reference_time is None:
            reference_time = django_timezone.now()
        
        # Convert to trading timezone
        if reference_time.tzinfo is None:
            reference_time = self.timezone.localize(reference_time)
        else:
            reference_time = reference_time.astimezone(self.timezone)
        
        # Find Monday 00:00 of current week
        days_since_monday = reference_time.weekday()
        week_start = reference_time.replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=days_since_monday)
        
        # Sunday 23:59:59 of current week
        week_end = week_start + timedelta(days=6, hours=23, minutes=59, seconds=59)
        
        return week_start, week_end
    
    def get_cache_key(self, symbol: str, week_start: datetime) -> str:
        """Generate cache key for weekly performance data"""
        week_str = week_start.strftime("%Y-W%U")  # Year-Week format
        return f"{self.cache_prefix}:{symbol}:{week_str}"
    
    def get_weekly_performance(self, symbol: str, reference_time: Optional[datetime] = None) -> WeeklyPerformance:
        """Get or create weekly performance data for symbol"""
        week_start, week_end = self.get_current_week_bounds(reference_time)
        cache_key = self.get_cache_key(symbol, week_start)
        
        # Try to get from cache
        cached_data = cache.get(cache_key)
        if cached_data:
            try:
                return WeeklyPerformance.from_dict(cached_data)
            except Exception as e:
                logger.warning(f"Failed to deserialize weekly performance for {symbol}: {e}")
        
        # Create new weekly performance record
        performance = WeeklyPerformance(
            symbol=symbol,
            week_start=week_start,
            week_end=week_end,
            total_pnl_pct=0.0,
            total_pnl_amount=Decimal('0.00'),
            trade_count=0,
            winning_trades=0,
            losing_trades=0,
            current_rr_strategy=RRStrategy.STANDARD_1_1,
            is_upgraded=False
        )
        
        # Cache the new record
        cache.set(cache_key, performance.to_dict(), timeout=WEEKLY_CACHE_TTL)
        
        return performance
    
    def update_weekly_performance(self, symbol: str, trade_pnl_pct: float, 
                                trade_pnl_amount: Decimal, is_winning: bool,
                                reference_time: Optional[datetime] = None) -> WeeklyPerformance:
        """Update weekly performance with new trade result"""
        performance = self.get_weekly_performance(symbol, reference_time)
        
        # Update metrics
        performance.total_pnl_pct += trade_pnl_pct
        performance.total_pnl_amount += trade_pnl_amount
        performance.trade_count += 1
        
        if is_winning:
            performance.winning_trades += 1
        else:
            performance.losing_trades += 1
        
        # Check for R:R upgrade
        upgrade_notification = None
        if (not performance.is_upgraded and 
            performance.total_pnl_pct >= WEEKLY_PROFIT_THRESHOLD and
            performance.current_rr_strategy == RRStrategy.STANDARD_1_1):
            
            # Upgrade to 1:2 R:R strategy
            old_strategy = performance.current_rr_strategy
            performance.current_rr_strategy = RRStrategy.UPGRADED_1_2
            performance.is_upgraded = True
            performance.upgrade_timestamp = django_timezone.now()
            
            # Create upgrade notification
            upgrade_notification = RRUpgradeNotification(
                symbol=symbol,
                old_strategy=old_strategy,
                new_strategy=performance.current_rr_strategy,
                weekly_pnl_pct=performance.total_pnl_pct,
                upgrade_timestamp=performance.upgrade_timestamp,
                week_start=performance.week_start,
                trade_count=performance.trade_count,
                message=f"🎯 {symbol} R:R STRATEGY UPGRADED! Weekly profit {performance.total_pnl_pct:.1f}% ≥ {WEEKLY_PROFIT_THRESHOLD}% → Now using 1:2 R:R with break-even logic"
            )
            
            logger.info(f"R:R Strategy upgraded for {symbol}: {old_strategy.value} → {performance.current_rr_strategy.value}")
        
        # Update cache
        week_start, _ = self.get_current_week_bounds(reference_time)
        cache_key = self.get_cache_key(symbol, week_start)
        cache.set(cache_key, performance.to_dict(), timeout=WEEKLY_CACHE_TTL)
        
        # Send Django notification if upgrade occurred
        if upgrade_notification:
            self._send_upgrade_notification(upgrade_notification)
        
        return performance
    
    def get_current_rr_strategy(self, symbol: str, reference_time: Optional[datetime] = None) -> RRStrategy:
        """Get current R:R strategy for symbol"""
        performance = self.get_weekly_performance(symbol, reference_time)
        return performance.current_rr_strategy
    
    def is_strategy_upgraded(self, symbol: str, reference_time: Optional[datetime] = None) -> bool:
        """Check if symbol has upgraded R:R strategy this week"""
        performance = self.get_weekly_performance(symbol, reference_time)
        return performance.is_upgraded
    
    def reset_weekly_state(self, symbol: Optional[str] = None, reference_time: Optional[datetime] = None):
        """Reset weekly state for symbol or all symbols (called on new week)"""
        week_start, _ = self.get_current_week_bounds(reference_time)
        
        if symbol:
            # Reset specific symbol
            cache_key = self.get_cache_key(symbol, week_start)
            cache.delete(cache_key)
            logger.info(f"Weekly state reset for {symbol}")
        else:
            # Reset all symbols (would need to track all active symbols)
            # For now, cache will naturally expire
            logger.info("Weekly state reset triggered (cache will expire naturally)")
    
    def get_all_weekly_performances(self, symbols: List[str], 
                                  reference_time: Optional[datetime] = None) -> Dict[str, WeeklyPerformance]:
        """Get weekly performance for multiple symbols"""
        return {symbol: self.get_weekly_performance(symbol, reference_time) for symbol in symbols}
    
    def _send_upgrade_notification(self, notification: RRUpgradeNotification):
        """Send Django notification for R:R strategy upgrade"""
        try:
            # Import here to avoid circular imports
            from django.db import models
            from django.contrib.contenttypes.models import ContentType
            
            # Try to create a notification record (if notifications app exists)
            try:
                from notifications.models import Notification
                
                Notification.objects.create(
                    title=f"R:R Strategy Upgraded - {notification.symbol}",
                    message=notification.message,
                    notification_type='rr_upgrade',
                    is_read=False,
                    metadata={
                        'symbol': notification.symbol,
                        'old_strategy': notification.old_strategy.value,
                        'new_strategy': notification.new_strategy.value,
                        'weekly_pnl_pct': notification.weekly_pnl_pct,
                        'trade_count': notification.trade_count,
                        'upgrade_timestamp': notification.upgrade_timestamp.isoformat()
                    }
                )
                
                logger.info(f"R:R upgrade notification created for {notification.symbol}")
                
            except ImportError:
                # Notifications app not available, log instead
                logger.info(f"R:R Upgrade Notification: {notification.message}")
                
        except Exception as e:
            logger.error(f"Failed to send R:R upgrade notification: {e}")

# ============================================================================
# BREAK-EVEN CALCULATION UTILITIES
# ============================================================================

class BreakEvenCalculator:
    """Calculate break-even levels for 1:2 R:R trades"""
    
    @staticmethod
    def get_pip_value(symbol: str) -> Decimal:
        """Get pip value for symbol"""
        if 'JPY' in symbol:
            return Decimal('0.01')  # JPY pairs
        else:
            return Decimal('0.0001')  # Major pairs
    
    @staticmethod
    def calculate_break_even(entry_price: Decimal, stop_loss: Decimal, 
                           take_profit: Decimal, direction: str, 
                           symbol: str) -> BreakEvenCalculation:
        """
        Calculate break-even price for 1:2 R:R trade
        
        Args:
            entry_price: Original entry price
            stop_loss: Original stop loss
            take_profit: Original take profit (1:2 R:R)
            direction: 'BUY' or 'SELL'
            symbol: Currency pair symbol
            
        Returns:
            BreakEvenCalculation with all levels
        """
        pip_value = BreakEvenCalculator.get_pip_value(symbol)
        buffer_amount = Decimal(str(BREAK_EVEN_BUFFER_PIPS)) * pip_value
        
        try:
            if direction.upper() == 'BUY':
                # BUY trade: SL below entry, TP above entry
                risk_amount = entry_price - stop_loss
                reward_amount = take_profit - entry_price
                
                # 1:1 level (halfway to full TP)
                halfway_tp = entry_price + risk_amount
                
                # Break-even price: entry + buffer for spread/commission
                breakeven_price = entry_price + buffer_amount
                
                reasoning = f"BUY: Entry={entry_price}, Risk={risk_amount}, 1:1 level={halfway_tp}, Break-even={breakeven_price}"
                
            else:  # SELL
                # SELL trade: SL above entry, TP below entry
                risk_amount = stop_loss - entry_price
                reward_amount = entry_price - take_profit
                
                # 1:1 level (halfway to full TP)
                halfway_tp = entry_price - risk_amount
                
                # Break-even price: entry - buffer for spread/commission
                breakeven_price = entry_price - buffer_amount
                
                reasoning = f"SELL: Entry={entry_price}, Risk={risk_amount}, 1:1 level={halfway_tp}, Break-even={breakeven_price}"
            
            # Validate R:R ratio is approximately 1:2
            if reward_amount > Decimal('0') and risk_amount > Decimal('0'):
                rr_ratio = reward_amount / risk_amount
                is_valid = abs(rr_ratio - Decimal('2.0')) < Decimal('0.3')  # Allow some tolerance
                if not is_valid:
                    reasoning += f" WARNING: R:R ratio {rr_ratio:.2f} not close to 2:1"
            else:
                is_valid = False
                reasoning += " ERROR: Invalid risk/reward amounts"
            
            return BreakEvenCalculation(
                original_entry=entry_price,
                original_sl=stop_loss,
                original_tp=take_profit,
                breakeven_price=breakeven_price,
                halfway_tp=halfway_tp,
                risk_amount=risk_amount,
                reward_amount=reward_amount,
                break_even_buffer_pips=BREAK_EVEN_BUFFER_PIPS,
                is_valid=is_valid,
                reasoning=reasoning
            )
            
        except Exception as e:
            return BreakEvenCalculation(
                original_entry=entry_price,
                original_sl=stop_loss,
                original_tp=take_profit,
                breakeven_price=entry_price,
                halfway_tp=entry_price,
                risk_amount=Decimal('0'),
                reward_amount=Decimal('0'),
                break_even_buffer_pips=BREAK_EVEN_BUFFER_PIPS,
                is_valid=False,
                reasoning=f"Calculation error: {e}"
            )

# ============================================================================
# INTEGRATION HELPERS
# ============================================================================

def get_recommended_rr_strategy(symbol: str, reference_time: Optional[datetime] = None) -> Tuple[RRStrategy, Dict[str, Any]]:
    """
    Get recommended R:R strategy for symbol with context
    
    Returns:
        Tuple of (RRStrategy, context_dict)
    """
    manager = WeeklyRiskStateManager()
    performance = manager.get_weekly_performance(symbol, reference_time)
    
    context = {
        'weekly_pnl_pct': performance.total_pnl_pct,
        'trade_count': performance.trade_count,
        'is_upgraded': performance.is_upgraded,
        'upgrade_timestamp': performance.upgrade_timestamp,
        'week_start': performance.week_start,
        'threshold_reached': performance.total_pnl_pct >= WEEKLY_PROFIT_THRESHOLD
    }
    
    return performance.current_rr_strategy, context

def update_symbol_performance(symbol: str, trade_pnl_pct: float, 
                            trade_pnl_amount: Decimal, is_winning: bool,
                            reference_time: Optional[datetime] = None) -> WeeklyPerformance:
    """Convenience function to update symbol performance"""
    manager = WeeklyRiskStateManager()
    return manager.update_weekly_performance(symbol, trade_pnl_pct, trade_pnl_amount, is_winning, reference_time)

def calculate_trade_break_even(entry_price: Decimal, stop_loss: Decimal, 
                             take_profit: Decimal, direction: str, 
                             symbol: str) -> BreakEvenCalculation:
    """Convenience function for break-even calculation"""
    return BreakEvenCalculator.calculate_break_even(entry_price, stop_loss, take_profit, direction, symbol)

def get_rr_strategy_for_llm(symbol: str, reference_time: Optional[datetime] = None) -> Dict[str, Any]:
    """
    Get R:R strategy information formatted for LLM prompt inclusion
    
    Returns:
        Dictionary with R:R strategy context for LLM
    """
    strategy, context = get_recommended_rr_strategy(symbol, reference_time)
    
    return {
        'current_rr_strategy': strategy.value,
        'is_upgraded_strategy': context['is_upgraded'],
        'weekly_performance_pct': context['weekly_pnl_pct'],
        'weekly_trade_count': context['trade_count'],
        'upgrade_threshold': WEEKLY_PROFIT_THRESHOLD,
        'break_even_logic_required': strategy == RRStrategy.UPGRADED_1_2,
        'strategy_description': _get_strategy_description(strategy, context)
    }

def _get_strategy_description(strategy: RRStrategy, context: Dict[str, Any]) -> str:
    """Generate human-readable strategy description"""
    if strategy == RRStrategy.STANDARD_1_1:
        return f"Standard 1:1 R:R (Weekly PnL: {context['weekly_pnl_pct']:.1f}%, {context['trade_count']} trades)"
    else:
        upgrade_time = ""
        if context.get('upgrade_timestamp'):
            upgrade_time = f" since {context['upgrade_timestamp'].strftime('%a %H:%M')}"
        return f"UPGRADED 1:2 R:R with break-even logic{upgrade_time} (Weekly PnL: {context['weekly_pnl_pct']:.1f}%, {context['trade_count']} trades)"

# ============================================================================
# TIMEZONE UTILITIES
# ============================================================================

def get_trading_session_timezone(session: TradingSession) -> pytz.BaseTzInfo:
    """Get timezone for trading session"""
    return pytz.timezone(session.value)

def is_new_trading_week(last_check: datetime, current_time: Optional[datetime] = None, 
                       session: TradingSession = TradingSession.NEW_YORK) -> bool:
    """Check if we've entered a new trading week since last check"""
    if current_time is None:
        current_time = django_timezone.now()
    
    tz = get_trading_session_timezone(session)
    
    # Convert both times to trading session timezone
    if last_check.tzinfo is None:
        last_check = tz.localize(last_check)
    else:
        last_check = last_check.astimezone(tz)
    
    if current_time.tzinfo is None:
        current_time = tz.localize(current_time)
    else:
        current_time = current_time.astimezone(tz)
    
    # Check if Monday 00:00 has passed between the two times
    last_monday = last_check.replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=last_check.weekday())
    current_monday = current_time.replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=current_time.weekday())
    
    return current_monday > last_monday

# ============================================================================
# EXPORT FOR TESTING AND INTEGRATION
# ============================================================================

__all__ = [
    'WeeklyRiskStateManager', 'BreakEvenCalculator', 'RRStrategy', 'TradingSession',
    'WeeklyPerformance', 'BreakEvenCalculation', 'RRUpgradeNotification',
    'get_recommended_rr_strategy', 'update_symbol_performance', 'calculate_trade_break_even',
    'get_rr_strategy_for_llm', 'is_new_trading_week', 'WEEKLY_PROFIT_THRESHOLD'
]