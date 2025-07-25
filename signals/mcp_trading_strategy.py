"""
MCP Trading Strategy - BOS + Break-and-Retest + 0.6 Pip Logic
Critical U-Cell 3 optimization component for Above Robust™ performance
Created: 2025-01-25 - Session #8 MCP Integration
"""

from typing import Dict, Any, List, Optional, Tuple
from decimal import Decimal
from dataclasses import dataclass
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


@dataclass
class BOSLevel:
    """Break of Structure level definition"""
    price: Decimal
    direction: str  # "BULLISH" or "BEARISH"
    timeframe: str  # "H1", "M15", "M5", etc.
    timestamp: datetime
    strength: float  # 1.0-10.0 signal strength
    volume_confirmation: bool = False


@dataclass
class BreakAndRetestSignal:
    """Break-and-Retest signal with 0.6 pip confirmation"""
    symbol: str
    direction: str  # "BUY" or "SELL"
    bos_level: BOSLevel
    break_price: Decimal
    retest_price: Decimal
    trigger_price: Decimal  # BOS + 0.6 pip
    stop_loss: Decimal
    take_profit: Decimal
    timeframe: str
    confidence: float  # 0.0-1.0
    risk_reward_ratio: float
    market_context: Dict[str, Any]


class MCPTradingStrategy:
    """
    MCP-Enhanced Trading Strategy
    Multi-timeframe BOS + Break-and-Retest with intelligent pip confirmation
    """
    
    def __init__(self):
        self.strategy_name = "BOS_BreakRetest_MCP"
        self.version = "1.0"
        
        # Strategy parameters
        self.pip_trigger_threshold = Decimal('0.0006')  # 0.6 pip for EURUSD
        self.timeframes = ['H1', 'M15', 'M5', 'M1']
        self.min_confidence = 0.7
        self.max_risk_per_trade = 0.01  # 1%
        
        # Market session preferences
        self.preferred_sessions = ['London', 'London-NY']
        
        # BOS confirmation requirements
        self.min_bos_strength = 6.0  # Out of 10
        self.require_volume_confirmation = True
        
    def analyze_market_structure(self, price_data: Dict[str, Any]) -> List[BOSLevel]:
        """
        Analyze market structure to identify BOS levels across timeframes
        
        Args:
            price_data: Dictionary containing OHLC data for multiple timeframes
            
        Returns:
            List of identified BOS levels with strength ratings
        """
        bos_levels = []
        
        for timeframe in self.timeframes:
            if timeframe not in price_data:
                continue
                
            tf_data = price_data[timeframe]
            
            # Analyze H1 for primary BOS
            if timeframe == 'H1':
                h1_bos = self._identify_h1_bos(tf_data)
                if h1_bos:
                    bos_levels.extend(h1_bos)
            
            # Analyze lower timeframes for confirmation
            elif timeframe in ['M15', 'M5']:
                lower_tf_bos = self._identify_lower_tf_bos(tf_data, timeframe)
                if lower_tf_bos:
                    bos_levels.extend(lower_tf_bos)
        
        # Filter by strength and confirmation
        filtered_levels = [
            level for level in bos_levels 
            if level.strength >= self.min_bos_strength
        ]
        
        return filtered_levels
    
    def _identify_h1_bos(self, h1_data: Dict[str, Any]) -> List[BOSLevel]:
        """Identify H1 timeframe BOS levels"""
        bos_levels = []
        
        try:
            # Extract OHLC data
            highs = h1_data.get('high', [])
            lows = h1_data.get('low', [])
            closes = h1_data.get('close', [])
            volumes = h1_data.get('volume', [])
            timestamps = h1_data.get('timestamp', [])
            
            if len(highs) < 10:  # Need minimum data points
                return bos_levels
            
            # Look for structure breaks in last 20 candles
            for i in range(10, min(len(highs), 20)):
                # Bullish BOS: Break above recent high
                recent_high = max(highs[i-10:i])
                if highs[i] > recent_high:
                    strength = self._calculate_bos_strength(
                        highs[i], recent_high, volumes[i] if volumes else 100
                    )
                    
                    if strength >= self.min_bos_strength:
                        bos_level = BOSLevel(
                            price=Decimal(str(highs[i])),
                            direction="BULLISH",
                            timeframe="H1",
                            timestamp=timestamps[i] if timestamps else datetime.now(),
                            strength=strength,
                            volume_confirmation=volumes[i] > sum(volumes[i-5:i])/5 if volumes else False
                        )
                        bos_levels.append(bos_level)
                
                # Bearish BOS: Break below recent low
                recent_low = min(lows[i-10:i])
                if lows[i] < recent_low:
                    strength = self._calculate_bos_strength(
                        recent_low, lows[i], volumes[i] if volumes else 100
                    )
                    
                    if strength >= self.min_bos_strength:
                        bos_level = BOSLevel(
                            price=Decimal(str(lows[i])),
                            direction="BEARISH", 
                            timeframe="H1",
                            timestamp=timestamps[i] if timestamps else datetime.now(),
                            strength=strength,
                            volume_confirmation=volumes[i] > sum(volumes[i-5:i])/5 if volumes else False
                        )
                        bos_levels.append(bos_level)
            
        except Exception as e:
            logger.error(f"H1 BOS identification error: {e}")
        
        return bos_levels
    
    def _identify_lower_tf_bos(self, tf_data: Dict[str, Any], timeframe: str) -> List[BOSLevel]:
        """Identify BOS levels on lower timeframes"""
        bos_levels = []
        
        try:
            highs = tf_data.get('high', [])
            lows = tf_data.get('low', [])
            timestamps = tf_data.get('timestamp', [])
            
            if len(highs) < 5:
                return bos_levels
            
            # Look for recent structure breaks (last 10 candles)
            for i in range(5, min(len(highs), 10)):
                # Simplified BOS detection for lower timeframes
                if highs[i] > max(highs[i-5:i]):
                    strength = 7.0  # Default strength for lower TF
                    
                    bos_level = BOSLevel(
                        price=Decimal(str(highs[i])),
                        direction="BULLISH",
                        timeframe=timeframe,
                        timestamp=timestamps[i] if timestamps else datetime.now(),
                        strength=strength,
                        volume_confirmation=True  # Assume confirmed for lower TF
                    )
                    bos_levels.append(bos_level)
                
                if lows[i] < min(lows[i-5:i]):
                    strength = 7.0
                    
                    bos_level = BOSLevel(
                        price=Decimal(str(lows[i])),
                        direction="BEARISH",
                        timeframe=timeframe,
                        timestamp=timestamps[i] if timestamps else datetime.now(),
                        strength=strength,
                        volume_confirmation=True
                    )
                    bos_levels.append(bos_level)
        
        except Exception as e:
            logger.error(f"{timeframe} BOS identification error: {e}")
        
        return bos_levels
    
    def _calculate_bos_strength(self, break_price: float, previous_level: float, volume: float) -> float:
        """Calculate BOS strength rating (1.0-10.0)"""
        try:
            # Distance factor (further = stronger)
            distance = abs(break_price - previous_level)
            distance_strength = min(distance * 10000, 3.0)  # Max 3 points for distance
            
            # Volume factor (higher volume = stronger)
            volume_strength = min(volume / 1000, 3.0)  # Max 3 points for volume
            
            # Base strength
            base_strength = 4.0
            
            total_strength = base_strength + distance_strength + volume_strength
            return min(total_strength, 10.0)
            
        except Exception:
            return 6.0  # Default strength
    
    def identify_break_and_retest(self, symbol: str, bos_levels: List[BOSLevel], 
                                current_price: Decimal, market_data: Dict[str, Any]) -> Optional[BreakAndRetestSignal]:
        """
        Identify break-and-retest opportunity with 0.6 pip confirmation
        
        Args:
            symbol: Trading symbol (e.g., "EURUSD")
            bos_levels: List of identified BOS levels
            current_price: Current market price
            market_data: Additional market context
            
        Returns:
            BreakAndRetestSignal if valid setup found, None otherwise
        """
        
        if not bos_levels:
            return None
        
        # Find most recent and strongest BOS level
        strongest_bos = max(bos_levels, key=lambda x: (x.strength, x.timestamp))
        
        # Check if we have a break-and-retest setup
        if strongest_bos.direction == "BULLISH":
            return self._check_bullish_setup(symbol, strongest_bos, current_price, market_data)
        else:
            return self._check_bearish_setup(symbol, strongest_bos, current_price, market_data)
    
    def _check_bullish_setup(self, symbol: str, bos_level: BOSLevel, 
                           current_price: Decimal, market_data: Dict[str, Any]) -> Optional[BreakAndRetestSignal]:
        """Check for bullish break-and-retest setup"""
        
        # Must be above BOS level
        if current_price <= bos_level.price:
            return None
        
        # Calculate 0.6 pip trigger above BOS
        trigger_price = bos_level.price + self.pip_trigger_threshold
        
        # Check if price has retested and confirmed above trigger
        if current_price >= trigger_price:
            
            # Calculate stop loss (below BOS level)
            stop_loss = bos_level.price - (self.pip_trigger_threshold * 2)  # 1.2 pip buffer
            
            # Calculate take profit (2:1 RR minimum)
            risk = trigger_price - stop_loss
            take_profit = trigger_price + (risk * 2)
            
            # Calculate confidence based on multiple factors
            confidence = self._calculate_signal_confidence(
                bos_level, current_price, trigger_price, market_data
            )
            
            if confidence >= self.min_confidence:
                return BreakAndRetestSignal(
                    symbol=symbol,
                    direction="BUY",
                    bos_level=bos_level,
                    break_price=bos_level.price,
                    retest_price=current_price,
                    trigger_price=trigger_price,
                    stop_loss=stop_loss,
                    take_profit=take_profit,
                    timeframe=bos_level.timeframe,
                    confidence=confidence,
                    risk_reward_ratio=2.0,
                    market_context=market_data
                )
        
        return None
    
    def _check_bearish_setup(self, symbol: str, bos_level: BOSLevel,
                           current_price: Decimal, market_data: Dict[str, Any]) -> Optional[BreakAndRetestSignal]:
        """Check for bearish break-and-retest setup"""
        
        # Must be below BOS level
        if current_price >= bos_level.price:
            return None
        
        # Calculate 0.6 pip trigger below BOS
        trigger_price = bos_level.price - self.pip_trigger_threshold
        
        # Check if price has retested and confirmed below trigger
        if current_price <= trigger_price:
            
            # Calculate stop loss (above BOS level)
            stop_loss = bos_level.price + (self.pip_trigger_threshold * 2)  # 1.2 pip buffer
            
            # Calculate take profit (2:1 RR minimum)
            risk = stop_loss - trigger_price
            take_profit = trigger_price - (risk * 2)
            
            # Calculate confidence
            confidence = self._calculate_signal_confidence(
                bos_level, current_price, trigger_price, market_data
            )
            
            if confidence >= self.min_confidence:
                return BreakAndRetestSignal(
                    symbol=symbol,
                    direction="SELL",
                    bos_level=bos_level,
                    break_price=bos_level.price,
                    retest_price=current_price,
                    trigger_price=trigger_price,
                    stop_loss=stop_loss,
                    take_profit=take_profit,
                    timeframe=bos_level.timeframe,
                    confidence=confidence,
                    risk_reward_ratio=2.0,
                    market_context=market_data
                )
        
        return None
    
    def _calculate_signal_confidence(self, bos_level: BOSLevel, current_price: Decimal,
                                   trigger_price: Decimal, market_data: Dict[str, Any]) -> float:
        """Calculate overall signal confidence (0.0-1.0)"""
        
        confidence_factors = []
        
        # BOS strength factor (0.3 weight)
        bos_strength_factor = bos_level.strength / 10.0
        confidence_factors.append(('bos_strength', bos_strength_factor, 0.3))
        
        # Volume confirmation factor (0.2 weight)
        volume_factor = 0.8 if bos_level.volume_confirmation else 0.4
        confidence_factors.append(('volume', volume_factor, 0.2))
        
        # Timeframe alignment factor (0.2 weight)
        tf_factor = 0.9 if bos_level.timeframe == 'H1' else 0.7
        confidence_factors.append(('timeframe', tf_factor, 0.2))
        
        # Market session factor (0.15 weight)
        current_session = market_data.get('session', 'Unknown')
        session_factor = 0.9 if current_session in self.preferred_sessions else 0.6
        confidence_factors.append(('session', session_factor, 0.15))
        
        # Spread factor (0.15 weight)
        spread = market_data.get('spread', 2.0)  # Default 2 pips
        spread_factor = max(0.3, 1.0 - (spread / 10.0))  # Lower spread = higher confidence
        confidence_factors.append(('spread', spread_factor, 0.15))
        
        # Calculate weighted confidence
        total_confidence = sum(factor * weight for _, factor, weight in confidence_factors)
        
        # Ensure confidence is between 0.0 and 1.0
        return max(0.0, min(1.0, total_confidence))
    
    def validate_trading_session(self, current_time: datetime) -> bool:
        """Validate if current time is within preferred trading sessions"""
        
        # Convert to London time for session check
        london_hour = current_time.hour  # Simplified - should use proper timezone conversion
        
        # London session: 8:00-17:00
        # London-NY overlap: 13:00-17:00
        if 8 <= london_hour <= 17:
            return True
        
        return False
    
    def get_strategy_summary(self) -> Dict[str, Any]:
        """Get strategy configuration summary"""
        
        return {
            'strategy_name': self.strategy_name,
            'version': self.version,
            'parameters': {
                'pip_trigger_threshold': float(self.pip_trigger_threshold),
                'timeframes': self.timeframes,
                'min_confidence': self.min_confidence,
                'max_risk_per_trade': self.max_risk_per_trade,
                'min_bos_strength': self.min_bos_strength,
                'preferred_sessions': self.preferred_sessions
            },
            'description': 'Multi-timeframe BOS + Break-and-Retest with 0.6 pip confirmation',
            'risk_management': 'Integrated SL/TP with 2:1 minimum RR',
            'quality_control': 'MCP-enhanced with Above Robust™ standards'
        }


def create_mcp_trading_strategy() -> MCPTradingStrategy:
    """Factory function to create MCP trading strategy instance"""
    return MCPTradingStrategy()


# Example usage and testing
if __name__ == "__main__":
    strategy = create_mcp_trading_strategy()
    print("MCP Trading Strategy initialized:")
    print(strategy.get_strategy_summary())