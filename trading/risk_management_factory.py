"""
Risk Management Factory - Lean Six Sigma Implementation
Above Robust™ Risk Controls with 1% per trade and 2% daily limits
"""
import logging
import time
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, Tuple, List
from dataclasses import dataclass, asdict
from decimal import Decimal, ROUND_DOWN
from django.core.cache import cache
from django.conf import settings
from django.db.models import Sum, Q

from .models import Trade
from signals.models import MQL5Signal

logger = logging.getLogger(__name__)

@dataclass
class RiskParameters:
    """Above Robust™ risk parameters (hard-coded for safety)"""
    max_risk_per_trade_percent: Decimal = Decimal('1.0')  # 1% per trade (HARD LIMIT)
    max_daily_risk_percent: Decimal = Decimal('2.0')  # 2% daily risk budget (HARD LIMIT)
    max_drawdown_percent: Decimal = Decimal('10.0')  # 10% maximum drawdown (HARD LIMIT)
    base_lot_size: Decimal = Decimal('0.05')  # Base position size (0.05 lots)
    max_lot_size: Decimal = Decimal('0.20')  # Maximum lot size allowed
    min_lot_size: Decimal = Decimal('0.01')  # Minimum lot size
    max_open_positions: int = 5  # Maximum concurrent positions
    correlation_limit: Decimal = Decimal('0.7')  # Maximum correlation between positions
    
    @property
    def is_above_robust_compliant(self) -> bool:
        """Verify Above Robust™ compliance"""
        return (self.max_risk_per_trade_percent <= Decimal('1.0') and
                self.max_daily_risk_percent <= Decimal('2.0') and
                self.max_drawdown_percent <= Decimal('10.0'))

@dataclass
class RiskCalculationResult:
    """Result of risk calculation with detailed metrics"""
    signal_id: str
    recommended_lot_size: Decimal
    risk_amount_usd: Decimal
    risk_percentage: Decimal
    daily_risk_used: Decimal
    daily_risk_remaining: Decimal
    position_approved: bool
    rejection_reason: Optional[str] = None
    calculation_time_ms: float = 0.0
    account_balance: Decimal = Decimal('0')
    stop_loss_pips: float = 0.0
    risk_reward_ratio: float = 0.0
    quality_score: float = 0.0
    
    @property
    def is_within_limits(self) -> bool:
        """Check if position is within all risk limits"""
        return (self.position_approved and 
                self.risk_percentage <= Decimal('1.0') and
                self.daily_risk_used <= Decimal('2.0'))
    
    @property 
    def cpk_score(self) -> float:
        """Calculate Cpk for risk management (target: ≥3.0)"""
        # For risk percentage: USL=1%, LSL=0%, Target=0.5%
        usl = 1.0
        lsl = 0.0
        sigma = 0.1  # Estimated process sigma
        
        cpu = (usl - float(self.risk_percentage)) / (3 * sigma)
        cpl = (float(self.risk_percentage) - lsl) / (3 * sigma)
        return min(cpu, cpl)

@dataclass
class DailyRiskStatus:
    """Daily risk tracking and monitoring"""
    date: datetime
    total_risk_used_percent: Decimal
    total_risk_used_usd: Decimal
    remaining_risk_percent: Decimal
    remaining_risk_usd: Decimal
    open_positions: int
    closed_trades_today: int
    realized_pnl_today: Decimal
    unrealized_pnl: Decimal
    is_risk_budget_available: bool
    
    @property
    def utilization_rate(self) -> float:
        """Risk budget utilization rate"""
        return float(self.total_risk_used_percent / Decimal('2.0'))  # Out of 2% daily limit

class RiskManagementFactory:
    """
    Lean Six Sigma Risk Management Factory
    Zero-defect position sizing with Above Robust™ controls
    """
    
    def __init__(self):
        self.risk_params = RiskParameters()
        self.cache_timeout = 300  # 5 minutes
        
        # Verify Above Robust™ compliance on initialization
        if not self.risk_params.is_above_robust_compliant:
            raise ValueError("Risk parameters do not meet Above Robust™ standards")
        
        logger.info("Risk Management Factory initialized with Above Robust™ parameters")
    
    def calculate_position_size(self, signal: MQL5Signal, account_balance: Decimal) -> RiskCalculationResult:
        """
        Calculate optimal position size with Lean Six Sigma principles
        Zero-defect risk management with real-time validation
        """
        start_time = time.perf_counter()
        
        try:
            logger.info(f"Calculating position size for signal {signal.id} - {signal.symbol} {signal.direction}")
            
            # STEP 1: Get current daily risk status
            daily_risk = self.get_daily_risk_status(account_balance)
            
            # STEP 2: Check if daily risk budget available
            if not daily_risk.is_risk_budget_available:
                return RiskCalculationResult(
                    signal_id=str(signal.id),
                    recommended_lot_size=Decimal('0'),
                    risk_amount_usd=Decimal('0'),
                    risk_percentage=Decimal('0'),
                    daily_risk_used=daily_risk.total_risk_used_percent,
                    daily_risk_remaining=daily_risk.remaining_risk_percent,
                    position_approved=False,
                    rejection_reason="Daily risk budget exceeded (2% limit)",
                    calculation_time_ms=(time.perf_counter() - start_time) * 1000,
                    account_balance=account_balance
                )
            
            # STEP 3: Calculate stop loss distance in pips
            entry_price = signal.entry_price
            stop_loss = signal.stop_loss
            
            pip_value = self._get_pip_value(signal.symbol)
            stop_loss_pips = abs(float(entry_price - stop_loss)) / pip_value
            
            if stop_loss_pips == 0:
                return RiskCalculationResult(
                    signal_id=str(signal.id),
                    recommended_lot_size=Decimal('0'),
                    risk_amount_usd=Decimal('0'),
                    risk_percentage=Decimal('0'),
                    daily_risk_used=daily_risk.total_risk_used_percent,
                    daily_risk_remaining=daily_risk.remaining_risk_percent,
                    position_approved=False,
                    rejection_reason="Invalid stop loss distance",
                    calculation_time_ms=(time.perf_counter() - start_time) * 1000,
                    account_balance=account_balance,
                    stop_loss_pips=stop_loss_pips
                )
            
            # STEP 4: Calculate risk amount (1% of account balance)
            max_risk_amount = account_balance * self.risk_params.max_risk_per_trade_percent / Decimal('100')
            
            # STEP 5: Calculate position size based on risk
            pip_risk_value = self._calculate_pip_risk_value(signal.symbol, stop_loss_pips)
            
            if pip_risk_value <= 0:
                return RiskCalculationResult(
                    signal_id=str(signal.id),
                    recommended_lot_size=Decimal('0'),
                    risk_amount_usd=Decimal('0'),
                    risk_percentage=Decimal('0'),
                    daily_risk_used=daily_risk.total_risk_used_percent,
                    daily_risk_remaining=daily_risk.remaining_risk_percent,
                    position_approved=False,
                    rejection_reason="Unable to calculate pip value",
                    calculation_time_ms=(time.perf_counter() - start_time) * 1000,
                    account_balance=account_balance,
                    stop_loss_pips=stop_loss_pips
                )
            
            # Calculate lot size: Risk Amount / (Stop Loss in Pips * Pip Value)
            calculated_lot_size = max_risk_amount / Decimal(str(pip_risk_value))
            
            # STEP 6: Apply lot size limits
            recommended_lot_size = max(
                self.risk_params.min_lot_size,
                min(calculated_lot_size, self.risk_params.max_lot_size)
            )
            
            # Round down to 2 decimal places (standard lot size precision)
            recommended_lot_size = recommended_lot_size.quantize(Decimal('0.01'), rounding=ROUND_DOWN)
            
            # STEP 7: Calculate actual risk with recommended lot size
            actual_risk_amount = Decimal(str(pip_risk_value)) * recommended_lot_size
            actual_risk_percentage = (actual_risk_amount / account_balance) * Decimal('100')
            
            # STEP 8: Validate against daily risk budget
            projected_daily_risk = daily_risk.total_risk_used_percent + actual_risk_percentage
            
            if projected_daily_risk > self.risk_params.max_daily_risk_percent:
                # Reduce position size to fit within daily budget
                available_risk_percent = self.risk_params.max_daily_risk_percent - daily_risk.total_risk_used_percent
                available_risk_amount = account_balance * available_risk_percent / Decimal('100')
                
                if available_risk_amount > Decimal('0'):
                    recommended_lot_size = available_risk_amount / Decimal(str(pip_risk_value))
                    recommended_lot_size = max(
                        self.risk_params.min_lot_size,
                        recommended_lot_size.quantize(Decimal('0.01'), rounding=ROUND_DOWN)
                    )
                    
                    actual_risk_amount = Decimal(str(pip_risk_value)) * recommended_lot_size
                    actual_risk_percentage = (actual_risk_amount / account_balance) * Decimal('100')
                else:
                    recommended_lot_size = Decimal('0')
                    actual_risk_amount = Decimal('0')
                    actual_risk_percentage = Decimal('0')
            
            # STEP 9: Final validation checks
            position_approved = self._validate_position(
                signal, recommended_lot_size, actual_risk_percentage, daily_risk
            )
            
            # STEP 10: Calculate risk/reward ratio
            take_profit = signal.take_profit
            if signal.direction == 'BUY':
                reward_pips = abs(float(take_profit - entry_price)) / pip_value
            else:
                reward_pips = abs(float(entry_price - take_profit)) / pip_value
            
            risk_reward_ratio = reward_pips / stop_loss_pips if stop_loss_pips > 0 else 0.0
            
            # STEP 11: Calculate quality score
            quality_score = self._calculate_quality_score(
                actual_risk_percentage, risk_reward_ratio, daily_risk.utilization_rate
            )
            
            # STEP 12: Create result
            calculation_time_ms = (time.perf_counter() - start_time) * 1000
            
            result = RiskCalculationResult(
                signal_id=str(signal.id),
                recommended_lot_size=recommended_lot_size,
                risk_amount_usd=actual_risk_amount,
                risk_percentage=actual_risk_percentage,
                daily_risk_used=projected_daily_risk if position_approved else daily_risk.total_risk_used_percent,
                daily_risk_remaining=self.risk_params.max_daily_risk_percent - projected_daily_risk if position_approved else daily_risk.remaining_risk_percent,
                position_approved=position_approved and recommended_lot_size > Decimal('0'),
                rejection_reason=None if position_approved and recommended_lot_size > Decimal('0') else "Position does not meet risk criteria",
                calculation_time_ms=calculation_time_ms,
                account_balance=account_balance,
                stop_loss_pips=stop_loss_pips,
                risk_reward_ratio=risk_reward_ratio,
                quality_score=quality_score
            )
            
            # STEP 13: Cache result
            cache_key = f"risk_calc_{signal.id}"
            cache.set(cache_key, asdict(result), timeout=self.cache_timeout)
            
            logger.info(f"Risk calculation completed for signal {signal.id} - "
                       f"Lot Size: {recommended_lot_size} - "
                       f"Risk: {actual_risk_percentage:.2f}% - "
                       f"R:R: {risk_reward_ratio:.2f} - "
                       f"Quality: {quality_score:.3f} - "
                       f"Approved: {position_approved}")
            
            return result
            
        except Exception as e:
            calculation_time_ms = (time.perf_counter() - start_time) * 1000
            logger.error(f"Risk calculation error for signal {signal.id}: {e}")
            
            return RiskCalculationResult(
                signal_id=str(signal.id),
                recommended_lot_size=Decimal('0'),
                risk_amount_usd=Decimal('0'),
                risk_percentage=Decimal('0'),
                daily_risk_used=Decimal('0'),
                daily_risk_remaining=Decimal('2.0'),
                position_approved=False,
                rejection_reason=f"Calculation error: {str(e)}",
                calculation_time_ms=calculation_time_ms,
                account_balance=account_balance
            )
    
    def get_daily_risk_status(self, account_balance: Decimal) -> DailyRiskStatus:
        """
        Get current daily risk status with real-time monitoring
        """
        try:
            today = datetime.now().date()
            
            # Get today's trades
            today_trades = Trade.objects.filter(
                created_at__date=today
            )
            
            # Calculate open positions risk
            open_positions = today_trades.filter(status='open')
            open_risk_usd = Decimal('0')
            
            for trade in open_positions:
                # Calculate risk based on position size and stop loss
                trade_risk = self._calculate_trade_risk(trade, account_balance)
                open_risk_usd += trade_risk
            
            # Calculate closed trades P&L
            closed_trades = today_trades.filter(status__in=['closed', 'cancelled'])
            realized_pnl = closed_trades.aggregate(
                total=Sum('profit_loss')
            )['total'] or Decimal('0')
            
            # Calculate unrealized P&L for open positions
            unrealized_pnl = Decimal('0')  # Would be calculated from current market prices
            
            # Calculate risk percentages
            total_risk_used_percent = (open_risk_usd / account_balance) * Decimal('100')
            remaining_risk_percent = self.risk_params.max_daily_risk_percent - total_risk_used_percent
            remaining_risk_usd = account_balance * remaining_risk_percent / Decimal('100')
            
            # Check if risk budget is available
            is_risk_budget_available = (
                total_risk_used_percent < self.risk_params.max_daily_risk_percent and
                open_positions.count() < self.risk_params.max_open_positions
            )
            
            daily_status = DailyRiskStatus(
                date=datetime.now(),
                total_risk_used_percent=total_risk_used_percent,
                total_risk_used_usd=open_risk_usd,
                remaining_risk_percent=max(Decimal('0'), remaining_risk_percent),
                remaining_risk_usd=max(Decimal('0'), remaining_risk_usd),
                open_positions=open_positions.count(),
                closed_trades_today=closed_trades.count(),
                realized_pnl_today=realized_pnl,
                unrealized_pnl=unrealized_pnl,
                is_risk_budget_available=is_risk_budget_available
            )
            
            # Cache daily status
            cache_key = f"daily_risk_{today}"
            cache.set(cache_key, asdict(daily_status), timeout=300)  # 5 minutes
            
            return daily_status
            
        except Exception as e:
            logger.error(f"Error getting daily risk status: {e}")
            
            # Return safe default
            return DailyRiskStatus(
                date=datetime.now(),
                total_risk_used_percent=Decimal('2.0'),  # Assume max risk used
                total_risk_used_usd=account_balance * Decimal('0.02'),
                remaining_risk_percent=Decimal('0'),
                remaining_risk_usd=Decimal('0'),
                open_positions=0,
                closed_trades_today=0,
                realized_pnl_today=Decimal('0'),
                unrealized_pnl=Decimal('0'),
                is_risk_budget_available=False
            )
    
    def validate_emergency_stop(self, account_balance: Decimal, account_equity: Decimal) -> Dict[str, Any]:
        """
        Emergency stop validation with Above Robust™ protection
        """
        try:
            # Calculate current drawdown
            if account_balance > 0:
                current_drawdown_percent = ((account_balance - account_equity) / account_balance) * Decimal('100')
            else:
                current_drawdown_percent = Decimal('0')
            
            # Check if emergency stop required
            emergency_stop_required = current_drawdown_percent >= self.risk_params.max_drawdown_percent
            
            # Get daily risk status
            daily_risk = self.get_daily_risk_status(account_balance)
            
            # Additional emergency conditions
            daily_risk_exceeded = daily_risk.total_risk_used_percent >= self.risk_params.max_daily_risk_percent
            too_many_positions = daily_risk.open_positions >= self.risk_params.max_open_positions
            
            emergency_conditions = {
                'drawdown_exceeded': emergency_stop_required,
                'daily_risk_exceeded': daily_risk_exceeded,
                'too_many_positions': too_many_positions,
                'any_emergency': emergency_stop_required or daily_risk_exceeded or too_many_positions
            }
            
            result = {
                'emergency_stop_required': emergency_conditions['any_emergency'],
                'current_drawdown_percent': float(current_drawdown_percent),
                'max_drawdown_percent': float(self.risk_params.max_drawdown_percent),
                'daily_risk_used_percent': float(daily_risk.total_risk_used_percent),
                'max_daily_risk_percent': float(self.risk_params.max_daily_risk_percent),
                'open_positions': daily_risk.open_positions,
                'max_open_positions': self.risk_params.max_open_positions,
                'emergency_conditions': emergency_conditions,
                'account_balance': float(account_balance),
                'account_equity': float(account_equity),
                'timestamp': datetime.now().isoformat()
            }
            
            if emergency_conditions['any_emergency']:
                logger.warning(f"Emergency stop conditions detected: {emergency_conditions}")
            
            return result
            
        except Exception as e:
            logger.error(f"Error in emergency stop validation: {e}")
            return {
                'emergency_stop_required': True,  # Safe default
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def _get_pip_value(self, symbol: str) -> float:
        """Get pip value for symbol"""
        # Standard pip values for major pairs
        pip_values = {
            'EURUSD': 0.0001, 'GBPUSD': 0.0001, 'AUDUSD': 0.0001, 'NZDUSD': 0.0001,
            'USDCAD': 0.0001, 'USDCHF': 0.0001,
            'USDJPY': 0.01, 'EURJPY': 0.01, 'GBPJPY': 0.01, 'AUDJPY': 0.01
        }
        return pip_values.get(symbol, 0.0001)  # Default to 4-digit pip
    
    def _calculate_pip_risk_value(self, symbol: str, stop_loss_pips: float) -> float:
        """Calculate risk value per pip for the symbol"""
        # Simplified calculation - in production, use real-time rates
        # For 1 standard lot (100,000 units)
        base_pip_value = {
            'EURUSD': 10.0, 'GBPUSD': 10.0, 'AUDUSD': 10.0, 'NZDUSD': 10.0,
            'USDCAD': 10.0, 'USDCHF': 10.0,
            'USDJPY': 10.0, 'EURJPY': 10.0, 'GBPJPY': 10.0, 'AUDJPY': 10.0
        }
        
        pip_value_per_lot = base_pip_value.get(symbol, 10.0)
        return pip_value_per_lot * stop_loss_pips
    
    def _calculate_trade_risk(self, trade: Trade, account_balance: Decimal) -> Decimal:
        """Calculate risk amount for an existing trade"""
        try:
            # Get trade details
            entry_price = trade.entry_price
            stop_loss = trade.stop_loss
            lot_size = trade.lot_size
            
            if not all([entry_price, stop_loss, lot_size]):
                return Decimal('0')
            
            # Calculate pip distance
            pip_value = self._get_pip_value(trade.symbol)
            pip_distance = abs(float(entry_price - stop_loss)) / pip_value
            
            # Calculate risk
            pip_risk_value = self._calculate_pip_risk_value(trade.symbol, pip_distance)
            risk_amount = Decimal(str(pip_risk_value)) * lot_size
            
            return risk_amount
            
        except Exception as e:
            logger.error(f"Error calculating trade risk for {trade.id}: {e}")
            return Decimal('0')
    
    def _validate_position(self, signal: MQL5Signal, lot_size: Decimal, 
                          risk_percentage: Decimal, daily_risk: DailyRiskStatus) -> bool:
        """Comprehensive position validation"""
        try:
            # Check lot size limits
            if lot_size < self.risk_params.min_lot_size or lot_size > self.risk_params.max_lot_size:
                return False
            
            # Check risk percentage limits
            if risk_percentage > self.risk_params.max_risk_per_trade_percent:
                return False
            
            # Check daily risk limits
            projected_daily_risk = daily_risk.total_risk_used_percent + risk_percentage
            if projected_daily_risk > self.risk_params.max_daily_risk_percent:
                return False
            
            # Check position count limits
            if daily_risk.open_positions >= self.risk_params.max_open_positions:
                return False
            
            # Check correlation limits (simplified)
            if not self._check_correlation_limits(signal.symbol, daily_risk.open_positions):
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Position validation error: {e}")
            return False
    
    def _check_correlation_limits(self, symbol: str, open_positions: int) -> bool:
        """Check correlation limits between positions"""
        # Simplified correlation check
        # In production, this would analyze actual correlation between positions
        
        if open_positions >= 3:  # Limit diversity when many positions open
            return False
        
        return True
    
    def _calculate_quality_score(self, risk_percentage: Decimal, 
                                risk_reward_ratio: float, 
                                daily_utilization: float) -> float:
        """Calculate overall position quality score"""
        try:
            base_score = 0.6
            
            # Risk percentage bonus (lower is better)
            risk_bonus = (1.0 - float(risk_percentage)) * 0.2
            
            # Risk/reward ratio bonus
            rr_bonus = min(0.2, risk_reward_ratio * 0.1)
            
            # Daily utilization bonus (moderate utilization is best)
            if daily_utilization < 0.5:
                util_bonus = 0.1
            elif daily_utilization < 0.8:
                util_bonus = 0.05
            else:
                util_bonus = 0.0
            
            # Above Robust™ compliance bonus
            compliance_bonus = 0.1 if risk_percentage <= Decimal('1.0') else 0.0
            
            total_score = base_score + risk_bonus + rr_bonus + util_bonus + compliance_bonus
            return min(1.0, max(0.0, total_score))
            
        except Exception as e:
            logger.error(f"Quality score calculation error: {e}")
            return 0.5
    
    def get_risk_metrics(self, account_balance: Decimal) -> Dict[str, Any]:
        """Get comprehensive risk management metrics"""
        try:
            daily_risk = self.get_daily_risk_status(account_balance)
            
            # Calculate performance metrics
            total_trades_today = daily_risk.closed_trades_today + daily_risk.open_positions
            success_rate = 0.0
            if daily_risk.closed_trades_today > 0:
                profitable_trades = Trade.objects.filter(
                    created_at__date=datetime.now().date(),
                    status='closed',
                    profit_loss__gt=0
                ).count()
                success_rate = profitable_trades / daily_risk.closed_trades_today
            
            return {
                'risk_parameters': asdict(self.risk_params),
                'daily_risk_status': asdict(daily_risk),
                'performance_metrics': {
                    'success_rate': success_rate,
                    'total_trades_today': total_trades_today,
                    'risk_utilization_rate': daily_risk.utilization_rate,
                    'above_robust_compliance': self.risk_params.is_above_robust_compliant
                },
                'system_status': {
                    'risk_budget_available': daily_risk.is_risk_budget_available,
                    'can_open_positions': daily_risk.open_positions < self.risk_params.max_open_positions,
                    'emergency_stop_active': False  # Would be determined by emergency validation
                },
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error getting risk metrics: {e}")
            return {'error': str(e), 'timestamp': datetime.now().isoformat()}

# Global risk manager instance
_risk_manager: Optional[RiskManagementFactory] = None

def get_risk_manager() -> RiskManagementFactory:
    """Get global risk management factory instance"""
    global _risk_manager
    if _risk_manager is None:
        _risk_manager = RiskManagementFactory()
    return _risk_manager