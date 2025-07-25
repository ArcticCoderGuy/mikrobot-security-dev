"""
Fibonacci-based Stop Loss & Take Profit Strategy
Advanced SL/TP optimization with customizable Fibonacci levels
Created: 2025-01-25 - Session #8 MCP Strategy Enhancement
"""

from typing import Dict, Any, List, Optional, Tuple
from decimal import Decimal
from dataclasses import dataclass
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


@dataclass
class FibonacciLevels:
    """Fibonacci retracement/extension levels"""
    fib_0: Decimal      # 0.0%
    fib_236: Decimal    # 23.6%
    fib_382: Decimal    # 38.2%
    fib_500: Decimal    # 50.0%
    fib_618: Decimal    # 61.8%
    fib_786: Decimal    # 78.6%
    fib_1000: Decimal   # 100.0%
    fib_1272: Decimal   # 127.2%
    fib_1618: Decimal   # 161.8%


@dataclass
class FibonacciSLTPResult:
    """Result of Fibonacci SL/TP calculation"""
    symbol: str
    direction: str
    entry_price: Decimal
    original_sl: Decimal
    original_tp: Decimal
    fibonacci_sl: Decimal
    fibonacci_tp: Decimal
    sl_fibonacci_level: str  # e.g., "0.236", "0.382"
    tp_fibonacci_level: str
    risk_reward_ratio: float
    fibonacci_confidence: float
    levels_used: FibonacciLevels
    customization_applied: bool = False
    user_sl_preference: Optional[str] = None


class FibonacciSLTPStrategy:
    """
    Fibonacci-based Stop Loss & Take Profit Strategy
    Default: SL at 0.382 (38.2%), customizable to 0.236, 0.500, 0.618
    """
    
    def __init__(self):
        self.strategy_name = "Fibonacci_SL_TP_Strategy"
        self.version = "1.0"
        
        # Default Fibonacci level for Stop Loss
        self.default_sl_fib_level = "0.382"  # 38.2% retracement
        
        # Available SL Fibonacci levels for user customization
        self.available_sl_levels = {
            "0.236": 0.236,  # 23.6% - Aggressive
            "0.382": 0.382,  # 38.2% - Default (balanced)
            "0.500": 0.500,  # 50.0% - Conservative
            "0.618": 0.618   # 61.8% - Very conservative
        }
        
        # Take Profit levels (extensions)
        self.default_tp_levels = ["1.272", "1.618"]  # 127.2% and 161.8% extensions
        
        # Risk management parameters
        self.min_risk_reward_ratio = 1.5
        self.max_risk_reward_ratio = 4.0
        
    def calculate_fibonacci_levels(self, high_price: Decimal, low_price: Decimal, 
                                 direction: str) -> FibonacciLevels:
        """
        Calculate Fibonacci retracement and extension levels
        
        Args:
            high_price: Recent swing high
            low_price: Recent swing low  
            direction: 'BUY' or 'SELL'
        """
        try:
            price_range = high_price - low_price
            
            if direction == 'BUY':
                # For BUY: Fibonacci retracements from high to low
                base_price = high_price
                fib_0 = high_price
                fib_236 = high_price - (price_range * Decimal('0.236'))
                fib_382 = high_price - (price_range * Decimal('0.382'))
                fib_500 = high_price - (price_range * Decimal('0.500'))
                fib_618 = high_price - (price_range * Decimal('0.618'))
                fib_786 = high_price - (price_range * Decimal('0.786'))
                fib_1000 = low_price
                
                # Extensions above high
                fib_1272 = high_price + (price_range * Decimal('0.272'))
                fib_1618 = high_price + (price_range * Decimal('0.618'))
                
            else:  # SELL
                # For SELL: Fibonacci retracements from low to high
                base_price = low_price
                fib_0 = low_price
                fib_236 = low_price + (price_range * Decimal('0.236'))
                fib_382 = low_price + (price_range * Decimal('0.382'))
                fib_500 = low_price + (price_range * Decimal('0.500'))
                fib_618 = low_price + (price_range * Decimal('0.618'))
                fib_786 = low_price + (price_range * Decimal('0.786'))
                fib_1000 = high_price
                
                # Extensions below low
                fib_1272 = low_price - (price_range * Decimal('0.272'))
                fib_1618 = low_price - (price_range * Decimal('0.618'))
            
            return FibonacciLevels(
                fib_0=fib_0,
                fib_236=fib_236,
                fib_382=fib_382,
                fib_500=fib_500,
                fib_618=fib_618,
                fib_786=fib_786,
                fib_1000=fib_1000,
                fib_1272=fib_1272,
                fib_1618=fib_1618
            )
            
        except Exception as e:
            logger.error(f"Fibonacci levels calculation error: {e}")
            # Return default levels based on price range
            return self._get_default_fibonacci_levels(high_price, low_price)
    
    def optimize_sl_tp_with_fibonacci(self, symbol: str, direction: str, entry_price: Decimal,
                                    current_sl: Decimal, current_tp: Decimal,
                                    market_data: Dict[str, Any],
                                    user_sl_preference: Optional[str] = None) -> FibonacciSLTPResult:
        """
        Optimize Stop Loss and Take Profit using Fibonacci levels
        
        Args:
            symbol: Trading symbol
            direction: 'BUY' or 'SELL'
            entry_price: Entry price for the trade
            current_sl: Current stop loss level
            current_tp: Current take profit level
            market_data: Market context data
            user_sl_preference: User's preferred SL Fibonacci level ("0.236", "0.382", etc.)
        """
        try:
            logger.debug(f"🔢 Fibonacci SL/TP optimization for {symbol} {direction}")
            
            # Get recent swing high/low from market data
            swing_high, swing_low = self._identify_swing_points(entry_price, market_data, direction)
            
            # Calculate Fibonacci levels
            fib_levels = self.calculate_fibonacci_levels(swing_high, swing_low, direction)
            
            # Determine SL Fibonacci level (user preference or default)
            sl_fib_level = user_sl_preference if user_sl_preference in self.available_sl_levels else self.default_sl_fib_level
            
            # Calculate optimized Stop Loss
            fibonacci_sl = self._calculate_fibonacci_sl(entry_price, fib_levels, direction, sl_fib_level)
            
            # Calculate optimized Take Profit
            fibonacci_tp = self._calculate_fibonacci_tp(entry_price, fib_levels, direction, fibonacci_sl)
            
            # Calculate risk/reward ratio
            if direction == 'BUY':
                risk = entry_price - fibonacci_sl
                reward = fibonacci_tp - entry_price
            else:
                risk = fibonacci_sl - entry_price
                reward = entry_price - fibonacci_tp
            
            rr_ratio = float(reward / risk) if risk > 0 else 0.0
            
            # Calculate confidence based on Fibonacci alignment
            fibonacci_confidence = self._calculate_fibonacci_confidence(
                entry_price, fibonacci_sl, fibonacci_tp, fib_levels, rr_ratio
            )
            
            result = FibonacciSLTPResult(
                symbol=symbol,
                direction=direction,
                entry_price=entry_price,
                original_sl=current_sl,
                original_tp=current_tp,
                fibonacci_sl=fibonacci_sl,
                fibonacci_tp=fibonacci_tp,
                sl_fibonacci_level=sl_fib_level,
                tp_fibonacci_level="1.272",  # Default TP extension
                risk_reward_ratio=rr_ratio,
                fibonacci_confidence=fibonacci_confidence,
                levels_used=fib_levels,
                customization_applied=user_sl_preference is not None,
                user_sl_preference=user_sl_preference
            )
            
            logger.info(f"🔢 Fibonacci optimization complete: SL={sl_fib_level}, RR={rr_ratio:.2f}, Confidence={fibonacci_confidence:.3f}")
            
            return result
            
        except Exception as e:
            logger.error(f"Fibonacci SL/TP optimization error: {e}")
            return self._create_fallback_result(symbol, direction, entry_price, current_sl, current_tp)
    
    def _identify_swing_points(self, entry_price: Decimal, market_data: Dict[str, Any], 
                             direction: str) -> Tuple[Decimal, Decimal]:
        """Identify recent swing high and low points"""
        try:
            # Try to get swing points from market data
            swing_high = market_data.get('recent_swing_high')
            swing_low = market_data.get('recent_swing_low')
            
            if swing_high and swing_low:
                return Decimal(str(swing_high)), Decimal(str(swing_low))
            
            # Fallback: Create swing points based on entry price and typical ranges
            entry_float = float(entry_price)
            
            if direction == 'BUY':
                # For BUY: swing low below entry, swing high above
                swing_low = Decimal(str(entry_float * 0.9985))  # ~15 pips below for EURUSD
                swing_high = Decimal(str(entry_float * 1.0015))  # ~15 pips above
            else:
                # For SELL: swing high above entry, swing low below
                swing_high = Decimal(str(entry_float * 1.0015))  # ~15 pips above
                swing_low = Decimal(str(entry_float * 0.9985))   # ~15 pips below
            
            return swing_high, swing_low
            
        except Exception as e:
            logger.error(f"Swing point identification error: {e}")
            # Ultra-safe fallback
            entry_float = float(entry_price)
            return Decimal(str(entry_float * 1.001)), Decimal(str(entry_float * 0.999))
    
    def _calculate_fibonacci_sl(self, entry_price: Decimal, fib_levels: FibonacciLevels,
                              direction: str, sl_fib_level: str) -> Decimal:
        """Calculate Stop Loss based on Fibonacci level"""
        try:
            # Get the Fibonacci price level
            fib_price_map = {
                "0.236": fib_levels.fib_236,
                "0.382": fib_levels.fib_382,
                "0.500": fib_levels.fib_500,
                "0.618": fib_levels.fib_618
            }
            
            fibonacci_sl_price = fib_price_map.get(sl_fib_level, fib_levels.fib_382)
            
            # Validate SL makes sense for direction
            if direction == 'BUY':
                # SL should be below entry price
                fibonacci_sl = min(fibonacci_sl_price, entry_price * Decimal('0.999'))
            else:
                # SL should be above entry price
                fibonacci_sl = max(fibonacci_sl_price, entry_price * Decimal('1.001'))
            
            return fibonacci_sl
            
        except Exception as e:
            logger.error(f"Fibonacci SL calculation error: {e}")
            # Fallback to safe SL
            if direction == 'BUY':
                return entry_price * Decimal('0.995')  # 50 pips below
            else:
                return entry_price * Decimal('1.005')  # 50 pips above
    
    def _calculate_fibonacci_tp(self, entry_price: Decimal, fib_levels: FibonacciLevels,
                              direction: str, fibonacci_sl: Decimal) -> Decimal:
        """Calculate Take Profit based on Fibonacci extensions"""
        try:
            # Use 1.272 extension as primary TP target
            if direction == 'BUY':
                fibonacci_tp = fib_levels.fib_1272
                # Ensure TP is above entry
                fibonacci_tp = max(fibonacci_tp, entry_price * Decimal('1.001'))
            else:
                fibonacci_tp = fib_levels.fib_1272
                # Ensure TP is below entry
                fibonacci_tp = min(fibonacci_tp, entry_price * Decimal('0.999'))
            
            # Validate risk/reward ratio
            if direction == 'BUY':
                risk = entry_price - fibonacci_sl
                reward = fibonacci_tp - entry_price
            else:
                risk = fibonacci_sl - entry_price
                reward = entry_price - fibonacci_tp
            
            # Adjust TP if R:R is too low
            if risk > 0:
                current_rr = float(reward / risk)
                if current_rr < self.min_risk_reward_ratio:
                    # Extend TP to achieve minimum R:R
                    required_reward = risk * Decimal(str(self.min_risk_reward_ratio))
                    if direction == 'BUY':
                        fibonacci_tp = entry_price + required_reward
                    else:
                        fibonacci_tp = entry_price - required_reward
            
            return fibonacci_tp
            
        except Exception as e:
            logger.error(f"Fibonacci TP calculation error: {e}")
            # Fallback TP with 2:1 R:R
            risk = abs(entry_price - fibonacci_sl)
            if direction == 'BUY':
                return entry_price + (risk * 2)
            else:
                return entry_price - (risk * 2)
    
    def _calculate_fibonacci_confidence(self, entry_price: Decimal, fibonacci_sl: Decimal,
                                      fibonacci_tp: Decimal, fib_levels: FibonacciLevels,
                                      rr_ratio: float) -> float:
        """Calculate confidence score for Fibonacci optimization"""
        try:
            confidence_factors = []
            
            # R:R ratio factor (0.3 weight)
            rr_factor = min(1.0, max(0.0, (rr_ratio - 1.0) / 3.0))  # Scale 1:1 to 4:1
            confidence_factors.append(('risk_reward', rr_factor, 0.3))
            
            # Fibonacci level alignment (0.4 weight)
            fib_alignment = self._check_fibonacci_alignment(entry_price, fib_levels)
            confidence_factors.append(('fib_alignment', fib_alignment, 0.4))
            
            # Price level validation (0.2 weight)
            level_validation = self._validate_price_levels(entry_price, fibonacci_sl, fibonacci_tp)
            confidence_factors.append(('level_validation', level_validation, 0.2))
            
            # Strategy consistency (0.1 weight)
            consistency_score = 0.8  # Base consistency for well-tested Fibonacci strategy
            confidence_factors.append(('consistency', consistency_score, 0.1))
            
            # Calculate weighted confidence
            total_confidence = sum(factor * weight for _, factor, weight in confidence_factors)
            
            return max(0.0, min(1.0, total_confidence))
            
        except Exception as e:
            logger.error(f"Fibonacci confidence calculation error: {e}")
            return 0.7  # Default moderate confidence
    
    def _check_fibonacci_alignment(self, entry_price: Decimal, fib_levels: FibonacciLevels) -> float:
        """Check how well entry price aligns with Fibonacci levels"""
        try:
            entry_float = float(entry_price)
            
            # Check proximity to key Fibonacci levels
            fib_prices = [
                float(fib_levels.fib_236), float(fib_levels.fib_382),
                float(fib_levels.fib_500), float(fib_levels.fib_618)
            ]
            
            # Find closest Fibonacci level
            min_distance = min(abs(entry_float - fib_price) for fib_price in fib_prices)
            
            # Convert distance to alignment score (closer = higher score)
            # Assuming ~10 pips tolerance for good alignment
            pip_distance = min_distance * 10000  # Convert to pips
            alignment_score = max(0.0, 1.0 - (pip_distance / 20.0))  # Full score within 20 pips
            
            return alignment_score
            
        except Exception:
            return 0.5  # Neutral alignment
    
    def _validate_price_levels(self, entry_price: Decimal, sl: Decimal, tp: Decimal) -> float:
        """Validate that price levels make logical sense"""
        try:
            validation_score = 1.0
            
            # Check minimum distances (avoid too tight levels)
            sl_distance = abs(float(entry_price) - float(sl)) * 10000  # In pips
            tp_distance = abs(float(entry_price) - float(tp)) * 10000  # In pips
            
            # Penalize if SL/TP too close to entry
            if sl_distance < 5.0:  # Less than 5 pips
                validation_score -= 0.3
            if tp_distance < 10.0:  # Less than 10 pips
                validation_score -= 0.2
            
            # Penalize if levels are too far (unrealistic)
            if sl_distance > 100.0:  # More than 100 pips
                validation_score -= 0.2
            if tp_distance > 300.0:  # More than 300 pips
                validation_score -= 0.1
            
            return max(0.0, validation_score)
            
        except Exception:
            return 0.5  # Neutral validation
    
    def _get_default_fibonacci_levels(self, high_price: Decimal, low_price: Decimal) -> FibonacciLevels:
        """Get default Fibonacci levels if calculation fails"""
        price_range = high_price - low_price
        mid_price = (high_price + low_price) / 2
        
        return FibonacciLevels(
            fib_0=high_price,
            fib_236=high_price - (price_range * Decimal('0.236')),
            fib_382=high_price - (price_range * Decimal('0.382')),
            fib_500=mid_price,
            fib_618=high_price - (price_range * Decimal('0.618')),
            fib_786=high_price - (price_range * Decimal('0.786')),
            fib_1000=low_price,
            fib_1272=high_price + (price_range * Decimal('0.272')),
            fib_1618=high_price + (price_range * Decimal('0.618'))
        )
    
    def _create_fallback_result(self, symbol: str, direction: str, entry_price: Decimal,
                              current_sl: Decimal, current_tp: Decimal) -> FibonacciSLTPResult:
        """Create fallback result if optimization fails"""
        return FibonacciSLTPResult(
            symbol=symbol,
            direction=direction,
            entry_price=entry_price,
            original_sl=current_sl,
            original_tp=current_tp,
            fibonacci_sl=current_sl,  # Keep original
            fibonacci_tp=current_tp,  # Keep original
            sl_fibonacci_level="0.382",
            tp_fibonacci_level="1.272",
            risk_reward_ratio=2.0,  # Assume reasonable R:R
            fibonacci_confidence=0.5,  # Neutral confidence
            levels_used=self._get_default_fibonacci_levels(entry_price * Decimal('1.001'), entry_price * Decimal('0.999')),
            customization_applied=False
        )
    
    def get_available_sl_levels(self) -> Dict[str, Dict[str, Any]]:
        """Get available SL Fibonacci levels with descriptions"""
        return {
            "0.236": {
                "percentage": "23.6%",
                "description": "Aggressive - Shallow retracement",
                "risk_level": "HIGH",
                "typical_use": "Strong trending markets"
            },
            "0.382": {
                "percentage": "38.2%", 
                "description": "Balanced - Default optimal level",
                "risk_level": "MEDIUM",
                "typical_use": "Most market conditions (recommended)"
            },
            "0.500": {
                "percentage": "50.0%",
                "description": "Conservative - Half retracement",
                "risk_level": "LOW",
                "typical_use": "Ranging or uncertain markets"
            },
            "0.618": {
                "percentage": "61.8%",
                "description": "Very Conservative - Deep retracement",
                "risk_level": "VERY_LOW", 
                "typical_use": "High volatility or news events"
            }
        }
    
    def get_strategy_summary(self) -> Dict[str, Any]:
        """Get Fibonacci strategy configuration summary"""
        return {
            'strategy_name': self.strategy_name,
            'version': self.version,
            'default_sl_level': f"{self.default_sl_fib_level} ({self.available_sl_levels[self.default_sl_fib_level]*100:.1f}%)",
            'available_sl_levels': list(self.available_sl_levels.keys()),
            'risk_reward_range': f"{self.min_risk_reward_ratio}:1 to {self.max_risk_reward_ratio}:1",
            'customization': 'User can select preferred SL Fibonacci level',
            'description': 'Advanced Fibonacci-based SL/TP optimization with user customization',
            'integration': 'Seamlessly integrated with MCP Trading Strategy'
        }


def create_fibonacci_sl_tp_strategy() -> FibonacciSLTPStrategy:
    """Factory function to create Fibonacci SL/TP strategy instance"""
    return FibonacciSLTPStrategy()


# Example usage
if __name__ == "__main__":
    strategy = create_fibonacci_sl_tp_strategy()
    print("Fibonacci SL/TP Strategy initialized:")
    print(strategy.get_strategy_summary())
    
    print("\nAvailable SL Levels:")
    for level, info in strategy.get_available_sl_levels().items():
        print(f"  {level}: {info['description']} ({info['risk_level']} risk)")