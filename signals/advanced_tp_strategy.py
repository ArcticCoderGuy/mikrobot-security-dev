"""
Advanced Take-Profit Strategy - Captain Picard's Sophisticated Trading System
Two-Phase TP Logic: Weekly Goals (1:1) → Added Profit (1:2) with Smart Break-Even
Created: 2025-01-25 - Session #8 Advanced Strategy Integration
"""

from typing import Dict, Any, List, Optional, Tuple
from decimal import Decimal
from datetime import datetime, timedelta
from dataclasses import dataclass
from enum import Enum
import logging

logger = logging.getLogger(__name__)

class TradingPhase(Enum):
    """Trading phase enumeration"""
    WEEKLY_GOAL = "weekly_goal"  # Phase 1: 1:1 trades until weekly target
    ADDED_PROFIT = "added_profit"  # Phase 2: 1:2 trades with BE management

class WeeklyTargetType(Enum):
    """Weekly target calculation type"""
    PER_PAIR = "per_pair"  # Default: Calculate per forex pair
    ACCOUNT_BALANCE = "account_balance"  # Option: Total account balance

@dataclass
class ATRValidation:
    """ATR validation result"""
    current_atr: float
    is_valid: bool
    atr_in_pips: float
    reason: str

@dataclass
class WeeklyGoalStatus:
    """Weekly goal tracking"""
    pair: str
    target_percentage: float
    current_profit: float
    goal_achieved: bool
    current_phase: TradingPhase
    week_start: datetime
    trades_this_week: int

@dataclass  
class AdvancedTPResult:
    """Advanced Take-Profit calculation result"""
    pair: str
    direction: str
    entry_price: Decimal
    stop_loss: Decimal
    take_profit: Decimal
    risk_reward_ratio: float
    trading_phase: TradingPhase
    position_size: float
    risk_percentage: float
    atr_pips: float
    weekly_goal_status: WeeklyGoalStatus
    break_even_price: Optional[Decimal] = None
    dynamic_be_buffer: float = 1.5  # pips
    trade_rationale: str = ""

class AdvancedTakeProfitStrategy:
    """
    Captain Picard's Advanced Take-Profit Strategy
    Phase 1: 1:1 trades with 0.382 Fib SL until weekly goal
    Phase 2: 1:2 trades with smart break-even at 1:1 mark
    """
    
    def __init__(self):
        self.strategy_name = "Advanced_TP_Strategy_Enterprise"
        self.version = "1.0"
        
        # Forex Major Pairs (8 pairs for London/NY/Tokyo sessions)
        self.forex_majors = [
            "EURUSD", "GBPUSD", "USDJPY", "USDCHF",
            "AUDUSD", "USDCAD", "NZDUSD", "EURGBP"
        ]
        
        # Weekly target options (user configurable)
        self.weekly_targets = [5.0, 7.5, 10.0, 12.5]  # Percentages
        self.default_weekly_target = 10.0  # 10% default
        
        # ATR constraints for safe trading
        self.min_atr_pips = 4.0   # Minimum ATR for trading
        self.max_atr_pips = 12.0  # Maximum ATR for trading
        
        # Risk management
        self.min_risk_percentage = 0.15  # 0.15% minimum risk per trade
        self.max_risk_percentage = 2.0   # 2.0% maximum risk per trade
        self.default_risk_percentage = 1.0  # 1.0% default
        
        # Fibonacci SL level (as specified by Captain)
        self.fibonacci_sl_level = 0.382  # 38.2% - allows ~3 losses before 1 win breaks even
        
        # Trading sessions (GMT/UTC - universal standard)
        self.trading_sessions = {
            "london": {"start": 8, "end": 17},    # 08:00-17:00 GMT
            "new_york": {"start": 13, "end": 22}, # 13:00-22:00 GMT  
            "tokyo": {"start": 23, "end": 8}      # 23:00-08:00 GMT (next day)
        }
        
        # Weekly goal storage (in production, this would be database)
        self._weekly_goals: Dict[str, WeeklyGoalStatus] = {}
        
    def validate_atr_range(self, pair: str, current_atr: float) -> ATRValidation:
        """
        Validate ATR is within safe trading range (4-12 pips)
        
        Args:
            pair: Currency pair (e.g., "EURUSD")
            current_atr: Current ATR value
            
        Returns:
            ATRValidation with result and reasoning
        """
        try:
            # Convert ATR to pips based on pair
            if "JPY" in pair:
                atr_pips = current_atr * 100  # JPY pairs: 0.01 = 1 pip
            else:
                atr_pips = current_atr * 10000  # Standard pairs: 0.0001 = 1 pip
            
            is_valid = self.min_atr_pips <= atr_pips <= self.max_atr_pips
            
            if atr_pips < self.min_atr_pips:
                reason = f"ATR too low ({atr_pips:.1f} pips < {self.min_atr_pips} pips) - Market too quiet"
            elif atr_pips > self.max_atr_pips:
                reason = f"ATR too high ({atr_pips:.1f} pips > {self.max_atr_pips} pips) - Market too volatile"
            else:
                reason = f"ATR optimal ({atr_pips:.1f} pips) - Safe trading conditions"
            
            return ATRValidation(
                current_atr=current_atr,
                is_valid=is_valid,
                atr_in_pips=atr_pips,
                reason=reason
            )
            
        except Exception as e:
            logger.error(f"ATR validation error for {pair}: {e}")
            return ATRValidation(
                current_atr=current_atr,
                is_valid=False,
                atr_in_pips=0.0,
                reason=f"ATR validation error: {e}"
            )
    
    def calculate_atr_position_size(self, pair: str, account_balance: float, 
                                  risk_percentage: float, current_atr: float,
                                  entry_price: Decimal) -> float:
        """
        Calculate position size based on ATR and risk percentage
        
        Args:
            pair: Currency pair
            account_balance: Current account balance
            risk_percentage: User's chosen risk percentage (0.15% - 2.0%)
            current_atr: Current ATR value
            entry_price: Trade entry price
            
        Returns:
            Position size in lots
        """
        try:
            # Validate ATR first
            atr_validation = self.validate_atr_range(pair, current_atr)
            if not atr_validation.is_valid:
                logger.warning(f"Invalid ATR for {pair}: {atr_validation.reason}")
                return 0.0
            
            # Calculate SL distance using Fibonacci level
            atr_pips = atr_validation.atr_in_pips
            sl_distance_pips = atr_pips * self.fibonacci_sl_level  # 38.2% of ATR
            
            # Convert risk percentage to decimal
            risk_amount = account_balance * (risk_percentage / 100.0)
            
            # Calculate pip value based on pair and account currency (assuming USD)
            if "JPY" in pair:
                pip_value = (0.01 / float(entry_price)) * 100000  # Standard lot for JPY pairs
            else:
                pip_value = 10.0  # $10 per pip for standard lot on major pairs
            
            # Calculate position size
            # Position Size = Risk Amount / (SL Distance in Pips × Pip Value)
            if sl_distance_pips > 0 and pip_value > 0:
                position_size = risk_amount / (sl_distance_pips * pip_value)
                
                # Ensure minimum position size and round to 2 decimal places
                position_size = max(0.01, round(position_size, 2))
                
                logger.debug(f"ATR Position Sizing for {pair}: {position_size} lots "
                           f"(Risk: {risk_percentage}%, ATR: {atr_pips:.1f} pips, "
                           f"SL Distance: {sl_distance_pips:.1f} pips)")
                
                return position_size
            else:
                logger.error(f"Invalid calculation parameters for {pair}")
                return 0.01  # Minimum position size fallback
                
        except Exception as e:
            logger.error(f"ATR position size calculation error for {pair}: {e}")
            return 0.01  # Minimum position size fallback
    
    def get_weekly_goal_status(self, pair: str, target_type: WeeklyTargetType = WeeklyTargetType.PER_PAIR,
                             weekly_target: float = None) -> WeeklyGoalStatus:
        """
        Get or create weekly goal status for a pair
        
        Args:
            pair: Currency pair
            target_type: Per pair or account balance calculation
            weekly_target: Target percentage (default: 10%)
            
        Returns:
            WeeklyGoalStatus object
        """
        try:
            weekly_target = weekly_target or self.default_weekly_target
            
            # Get current week start (Sunday)
            now = datetime.utcnow()
            days_since_sunday = now.weekday() + 1 if now.weekday() != 6 else 0
            week_start = now - timedelta(days=days_since_sunday)
            week_start = week_start.replace(hour=0, minute=0, second=0, microsecond=0)
            
            # Check if we need to reset weekly goal (new week)
            goal_key = f"{pair}_{target_type.value}"
            if goal_key not in self._weekly_goals or self._weekly_goals[goal_key].week_start < week_start:
                # Create new weekly goal
                self._weekly_goals[goal_key] = WeeklyGoalStatus(
                    pair=pair,
                    target_percentage=weekly_target,
                    current_profit=0.0,
                    goal_achieved=False,
                    current_phase=TradingPhase.WEEKLY_GOAL,
                    week_start=week_start,
                    trades_this_week=0
                )
                logger.info(f"New weekly goal created for {pair}: {weekly_target}% target")
            
            return self._weekly_goals[goal_key]
            
        except Exception as e:
            logger.error(f"Weekly goal status error for {pair}: {e}")
            # Return default status
            return WeeklyGoalStatus(
                pair=pair,
                target_percentage=weekly_target or self.default_weekly_target,
                current_profit=0.0,
                goal_achieved=False,
                current_phase=TradingPhase.WEEKLY_GOAL,
                week_start=datetime.utcnow(),
                trades_this_week=0
            )
    
    def calculate_advanced_tp(self, pair: str, direction: str, entry_price: Decimal,
                            account_balance: float, current_atr: float,
                            risk_percentage: float = None, weekly_target: float = None,
                            target_type: WeeklyTargetType = WeeklyTargetType.PER_PAIR) -> AdvancedTPResult:
        """
        Calculate advanced take-profit with two-phase logic
        
        Args:
            pair: Currency pair (e.g., "EURUSD")
            direction: "BUY" or "SELL"
            entry_price: Entry price for the trade
            account_balance: Current account balance
            current_atr: Current ATR value for the pair
            risk_percentage: Risk per trade (0.15% - 2.0%)
            weekly_target: Weekly profit target percentage
            target_type: Per pair or account balance calculation
            
        Returns:
            AdvancedTPResult with complete trade setup
        """
        try:
            # Validate inputs
            if pair not in self.forex_majors:
                raise ValueError(f"Pair {pair} not in supported majors: {self.forex_majors}")
            
            risk_percentage = risk_percentage or self.default_risk_percentage
            if not (self.min_risk_percentage <= risk_percentage <= self.max_risk_percentage):
                raise ValueError(f"Risk percentage {risk_percentage}% outside allowed range")
            
            # Validate ATR
            atr_validation = self.validate_atr_range(pair, current_atr)
            if not atr_validation.is_valid:
                raise ValueError(f"ATR validation failed: {atr_validation.reason}")
            
            # Get weekly goal status
            weekly_goal = self.get_weekly_goal_status(pair, target_type, weekly_target)
            
            # Calculate position size based on ATR
            position_size = self.calculate_atr_position_size(
                pair, account_balance, risk_percentage, current_atr, entry_price
            )
            
            # Calculate SL distance using Fibonacci level (38.2% of ATR)
            atr_pips = atr_validation.atr_in_pips
            sl_distance_pips = atr_pips * self.fibonacci_sl_level
            
            # Convert pips to price distance
            if "JPY" in pair:
                pip_value = Decimal('0.01')  # JPY pairs
            else:
                pip_value = Decimal('0.0001')  # Standard pairs
            
            sl_distance = Decimal(str(sl_distance_pips)) * pip_value
            
            # Calculate SL and TP based on direction and current phase
            if direction == "BUY":
                stop_loss = entry_price - sl_distance
                
                if weekly_goal.current_phase == TradingPhase.WEEKLY_GOAL:
                    # Phase 1: 1:1 trades
                    take_profit = entry_price + sl_distance  # 1:1 risk/reward
                    risk_reward_ratio = 1.0
                    trade_rationale = f"Phase 1: Weekly goal pursuit (1:1 trade)"
                else:
                    # Phase 2: 1:2 trades with BE management
                    take_profit = entry_price + (sl_distance * 2)  # 1:2 risk/reward
                    risk_reward_ratio = 2.0
                    trade_rationale = f"Phase 2: Added profit hunt (1:2 trade with BE at 1:1)"
            else:  # SELL
                stop_loss = entry_price + sl_distance
                
                if weekly_goal.current_phase == TradingPhase.WEEKLY_GOAL:
                    # Phase 1: 1:1 trades
                    take_profit = entry_price - sl_distance  # 1:1 risk/reward
                    risk_reward_ratio = 1.0
                    trade_rationale = f"Phase 1: Weekly goal pursuit (1:1 trade)"
                else:
                    # Phase 2: 1:2 trades with BE management
                    take_profit = entry_price - (sl_distance * 2)  # 1:2 risk/reward
                    risk_reward_ratio = 2.0
                    trade_rationale = f"Phase 2: Added profit hunt (1:2 trade with BE at 1:1)"
            
            # Calculate break-even price for Phase 2 trades
            break_even_price = None
            if weekly_goal.current_phase == TradingPhase.ADDED_PROFIT:
                # BE price is entry + dynamic buffer for costs
                be_buffer_price = Decimal(str(self._calculate_dynamic_be_buffer(pair))) * pip_value
                if direction == "BUY":
                    break_even_price = entry_price + be_buffer_price
                else:
                    break_even_price = entry_price - be_buffer_price
            
            return AdvancedTPResult(
                pair=pair,
                direction=direction,
                entry_price=entry_price,
                stop_loss=stop_loss,
                take_profit=take_profit,
                risk_reward_ratio=risk_reward_ratio,
                trading_phase=weekly_goal.current_phase,
                position_size=position_size,
                risk_percentage=risk_percentage,
                atr_pips=atr_pips,
                weekly_goal_status=weekly_goal,
                break_even_price=break_even_price,
                dynamic_be_buffer=self._calculate_dynamic_be_buffer(pair),
                trade_rationale=trade_rationale
            )
            
        except Exception as e:
            logger.error(f"Advanced TP calculation error for {pair}: {e}")
            raise
    
    def _calculate_dynamic_be_buffer(self, pair: str) -> float:
        """
        Calculate dynamic break-even buffer based on typical broker costs
        
        Args:
            pair: Currency pair
            
        Returns:
            Buffer in pips (typically 1-2 pips)
        """
        try:
            # Base spread estimates for major pairs (in pips)
            typical_spreads = {
                "EURUSD": 0.8, "GBPUSD": 1.2, "USDJPY": 0.9, "USDCHF": 1.1,
                "AUDUSD": 1.3, "USDCAD": 1.4, "NZDUSD": 1.6, "EURGBP": 1.5
            }
            
            spread = typical_spreads.get(pair, 1.5)  # Default 1.5 pips
            commission_buffer = 0.5  # Additional buffer for commission
            
            # Total buffer: spread + commission + small safety margin
            dynamic_buffer = spread + commission_buffer + 0.2  # ~1.5-2.5 pips total
            
            return round(dynamic_buffer, 1)
            
        except Exception as e:
            logger.error(f"Dynamic BE buffer calculation error for {pair}: {e}")
            return 1.5  # Default 1.5 pip buffer
    
    def update_weekly_progress(self, pair: str, profit_pips: float, 
                             target_type: WeeklyTargetType = WeeklyTargetType.PER_PAIR) -> bool:
        """
        Update weekly progress and check if goal achieved
        
        Args:
            pair: Currency pair
            profit_pips: Profit/loss in pips from completed trade
            target_type: Per pair or account balance calculation
            
        Returns:
            True if weekly goal achieved and phase should switch
        """
        try:
            goal_key = f"{pair}_{target_type.value}"
            if goal_key not in self._weekly_goals:
                logger.warning(f"No weekly goal found for {pair}")
                return False
            
            weekly_goal = self._weekly_goals[goal_key]
            
            # Update progress
            weekly_goal.current_profit += profit_pips
            weekly_goal.trades_this_week += 1
            
            # Check if goal achieved
            if not weekly_goal.goal_achieved and weekly_goal.current_profit >= weekly_goal.target_percentage:
                weekly_goal.goal_achieved = True
                weekly_goal.current_phase = TradingPhase.ADDED_PROFIT
                
                logger.info(f"🎯 Weekly goal achieved for {pair}! "
                          f"Switching to Added Profit mode (1:2 trades)")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Weekly progress update error for {pair}: {e}")
            return False
    
    def is_trading_session_active(self, current_time: datetime = None) -> Dict[str, bool]:
        """
        Check which trading sessions are currently active
        
        Args:
            current_time: Current UTC time (default: now)
            
        Returns:
            Dictionary with session names and active status
        """
        try:
            current_time = current_time or datetime.utcnow()
            current_hour = current_time.hour
            
            active_sessions = {}
            
            for session_name, times in self.trading_sessions.items():
                start_hour = times["start"]
                end_hour = times["end"]
                
                if session_name == "tokyo" and start_hour > end_hour:
                    # Tokyo session spans midnight
                    is_active = current_hour >= start_hour or current_hour < end_hour
                else:
                    is_active = start_hour <= current_hour < end_hour
                
                active_sessions[session_name] = is_active
            
            return active_sessions
            
        except Exception as e:
            logger.error(f"Trading session check error: {e}")
            return {"london": False, "new_york": False, "tokyo": False}
    
    def get_strategy_summary(self) -> Dict[str, Any]:
        """Get comprehensive strategy summary"""
        return {
            'strategy_name': self.strategy_name,
            'version': self.version,
            'forex_majors': self.forex_majors,
            'trading_phases': {
                'phase_1': 'Weekly Goal (1:1 trades with 0.382 Fib SL)',
                'phase_2': 'Added Profit (1:2 trades with BE at 1:1)'
            },
            'atr_constraints': {
                'min_pips': self.min_atr_pips,
                'max_pips': self.max_atr_pips,
                'purpose': 'Safe trading conditions'
            },
            'risk_management': {
                'min_risk': f"{self.min_risk_percentage}%",
                'max_risk': f"{self.max_risk_percentage}%",
                'default_risk': f"{self.default_risk_percentage}%",
                'fibonacci_sl': f"{self.fibonacci_sl_level*100}%"
            },
            'weekly_targets': [f"{t}%" for t in self.weekly_targets],
            'trading_sessions': self.trading_sessions,
            'description': "Captain Picard's Advanced Two-Phase Take-Profit Strategy"
        }

def create_advanced_tp_strategy() -> AdvancedTakeProfitStrategy:
    """Factory function to create Advanced TP strategy instance"""
    return AdvancedTakeProfitStrategy()

# Example usage
if __name__ == "__main__":
    strategy = create_advanced_tp_strategy()
    print("🚀 Advanced Take-Profit Strategy initialized:")
    print(f"Strategy: {strategy.strategy_name} v{strategy.version}")
    
    # Test ATR validation
    atr_test = strategy.validate_atr_range("EURUSD", 0.0008)  # 8 pips
    print(f"\n✅ ATR Validation: {atr_test.reason}")
    
    # Test weekly goal
    weekly_goal = strategy.get_weekly_goal_status("EURUSD", WeeklyTargetType.PER_PAIR, 10.0)
    print(f"📊 Weekly Goal: {weekly_goal.pair} - {weekly_goal.target_percentage}% target")
    print(f"Phase: {weekly_goal.current_phase.value}")
    
    print("\n🎯 Advanced TP Strategy: Ready for Enterprise deployment!")